"""
SDK Patches for iflow-cli-sdk

Monkey patches для добавления функциональности, которая ещё не реализована в SDK.

Текущие патчи:
- _iflow/user/questions: обработка запросов вопросов к пользователю от агента
"""

import logging
from dataclasses import dataclass
from typing import Any, Dict, List

# Применяем патчи при импорте
logger = logging.getLogger(__name__)


# =============================================================================
# Новый тип сообщения для вопросов пользователю
# =============================================================================

@dataclass
class UserQuestionsMessage:
    """Сообщение с вопросами от агента к пользователю.
    
    Атрибуты:
        questions: Список вопросов, каждый содержит:
            - question: Текст вопроса
            - header: Заголовок (короткая метка)
            - options: Список вариантов ответа (может быть пустым для свободного ввода)
            - multi_select: Можно ли выбрать несколько вариантов
        request_id: ID запроса для отправки ответа
        session_id: ID сессии
    """
    questions: List[Dict[str, Any]]
    request_id: int
    session_id: str = ""


# =============================================================================
# Monkey Patch для ACPProtocol
# =============================================================================

def _apply_protocol_patch():
    """Применяет патч к ACPProtocol._handle_client_method."""
    
    from iflow_sdk._internal.protocol import ACPProtocol, PendingRequest
    from time import time
    
    # Сохраняем оригинальный метод
    _original_handle_client_method = ACPProtocol._handle_client_method
    
    async def _patched_handle_client_method(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Патченный обработчик клиентских методов от iFlow."""
        method = data.get("method")
        params = data.get("params", {})
        request_id = data.get("id")
        
        # Обработка _iflow/user/questions
        if method == "_iflow/user/questions":
            logger.info("Received user questions request: %s", params)
            
            # Извлекаем вопросы из params
            questions = params.get("questions", [])
            session_id = params.get("sessionId", "")
            
            # Создаём Future для ожидания ответа (как в permission_request)
            if request_id is not None:
                import asyncio
                response_future = asyncio.Future()
                pending_req = PendingRequest(
                    future=response_future,
                    created_at=time(),
                    ttl=300.0
                )
                # Используем тот же словарь что и для permission requests
                self._pending_permission_requests[request_id] = pending_req
                logger.info(
                    "Waiting for user answers (request_id=%d, pending=%d)",
                    request_id,
                    len(self._pending_permission_requests)
                )
            
            return {
                "type": "user_questions",
                "questions": questions,
                "request_id": request_id,
                "session_id": session_id,
                "needs_user_response": True,
            }
        
        # Все остальные методы - делегируем оригиналу
        return await _original_handle_client_method(self, data)
    
    # Применяем патч
    ACPProtocol._handle_client_method = _patched_handle_client_method
    logger.info("Applied ACPProtocol patch for _iflow/user/questions")


# =============================================================================
# Метод для отправки ответов на вопросы
# =============================================================================

def _add_respond_method():
    """Добавляет метод respond_to_user_questions в ACPProtocol."""
    
    from iflow_sdk._internal.protocol import ACPProtocol
    
    async def respond_to_user_questions(
        self,
        request_id: int,
        answers: List[Dict[str, Any]],
        questions: List[Dict[str, Any]] = None,
    ) -> None:
        """Отправляет ответы на вопросы пользователя.
        
        Args:
            request_id: ID запроса вопросов
            answers: Список ответов в формате:
                [{"question": 0, "selectedIndex": 1, "answer": "..."}]
            questions: Оригинальные вопросы (нужны для получения header)
        """
        if request_id not in self._pending_permission_requests:
            logger.warning("Unknown request_id %d, sending anyway", request_id)
        
        # Формат ответа для _iflow/user/questions:
        # {
        #   "answers": {
        #     "Header1": "selected_label",           // одиночный выбор
        #     "Header2": ["label1", "label2"]        // множественный выбор
        #   }
        # }
        # Ключи - это header вопроса, значения - label(s) выбранных опций
        
        formatted_answers = {}
        
        for ans in answers:
            q_idx = ans.get("question", 0)
            
            # Получаем header вопроса
            header = None
            if questions and q_idx < len(questions):
                header = questions[q_idx].get("header", f"Question {q_idx}")
            else:
                header = f"Question {q_idx}"
            
            # Формируем значение ответа
            if "selected" in ans and ans["selected"]:
                # Множественный выбор - массив labels
                if isinstance(ans["selected"], list):
                    formatted_answers[header] = ans["selected"]
                else:
                    formatted_answers[header] = [ans["selected"]]
            elif "selectedIndices" in ans and ans["selectedIndices"]:
                # Конвертируем индексы в labels
                if questions and q_idx < len(questions):
                    options = questions[q_idx].get("options", [])
                    labels = [options[i].get("label", str(i)) 
                             for i in ans["selectedIndices"] if i < len(options)]
                    formatted_answers[header] = labels
            elif "selectedIndex" in ans:
                # Одиночный выбор по индексу - конвертируем в label
                if questions and q_idx < len(questions):
                    options = questions[q_idx].get("options", [])
                    idx = ans["selectedIndex"]
                    if idx < len(options):
                        formatted_answers[header] = options[idx].get("label", str(idx))
                    else:
                        formatted_answers[header] = str(idx)
                else:
                    formatted_answers[header] = str(ans["selectedIndex"])
            else:
                # Текстовый ответ
                formatted_answers[header] = ans.get("answer", "")
        
        response = {
            "answers": formatted_answers
        }
        
        await self._send_response(request_id, response)
        logger.info("Sent user answers for request %d: %s", request_id, formatted_answers)
        
        # Удаляем из pending и resolve future
        if request_id in self._pending_permission_requests:
            pending_req = self._pending_permission_requests.pop(request_id)
            if not pending_req.future.done():
                pending_req.future.set_result(response)
    
    # Добавляем метод, если его ещё нет
    if not hasattr(ACPProtocol, 'respond_to_user_questions'):
        ACPProtocol.respond_to_user_questions = respond_to_user_questions
        logger.info("Added respond_to_user_questions method to ACPProtocol")


# =============================================================================
# Monkey Patch для IFlowClient._process_message
# =============================================================================

def _apply_client_patch():
    """Применяет патч к IFlowClient._process_message для обработки user_questions."""
    
    from iflow_sdk.client import IFlowClient
    
    # Сохраняем оригинальный метод
    _original_process_message = IFlowClient._process_message
    
    def _patched_process_message(self, data: Dict[str, Any]):
        """Патченный обработчик сообщений client."""
        msg_type = data.get("type")
        
        # Обработка user_questions
        if msg_type == "user_questions":
            questions = data.get("questions", [])
            request_id = data.get("request_id")
            session_id = data.get("session_id", "")
            
            logger.info("Creating UserQuestionsMessage with %d questions", len(questions))
            
            return UserQuestionsMessage(
                questions=questions,
                request_id=request_id,
                session_id=session_id,
            )
        
        # Все остальные типы - делегируем оригиналу
        return _original_process_message(self, data)
    
    # Применяем патч
    IFlowClient._process_message = _patched_process_message
    logger.info("Applied IFlowClient patch for user_questions")


# =============================================================================
# Инициализация патчей
# =============================================================================

def apply_patches():
    """Применяет все патчи к SDK."""
    _apply_protocol_patch()
    _add_respond_method()
    _apply_client_patch()
    logger.info("All SDK patches applied successfully")


# Применяем при импорте модуля
apply_patches()
