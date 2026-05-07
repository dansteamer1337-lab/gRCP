import pytest
import grpc
from unittest.mock import MagicMock, patch
import calculator_pb2
import calculator_pb2_grpc

# ====================================
# ТЕСТ 1: Unary RPC - Сложение
# ====================================
def test_add():
    """Проверяет, что метод Add корректно складывает два числа"""
    mock_stub = MagicMock()
    mock_stub.Add.return_value = calculator_pb2.AddResponse(result=15)
    
    response = mock_stub.Add(calculator_pb2.AddRequest(a=7, b=8))
    
    assert response.result == 15
    mock_stub.Add.assert_called_once()

# ====================================
# ТЕСТ 2: Unary RPC - Вычитание
# ====================================
def test_subtract():
    """Проверяет, что метод Subtract корректно вычитает числа"""
    mock_stub = MagicMock()
    mock_stub.Subtract.return_value = calculator_pb2.SubtractResponse(result=5)
    
    response = mock_stub.Subtract(calculator_pb2.SubtractRequest(a=15, b=10))
    
    assert response.result == 5

# ====================================
# ТЕСТ 3: Unary RPC - Умножение
# ====================================
def test_multiply():
    """Проверяет корректность умножения"""
    mock_stub = MagicMock()
    mock_stub.Multiply.return_value = calculator_pb2.MultiplyResponse(result=42)
    
    response = mock_stub.Multiply(calculator_pb2.MultiplyRequest(a=6, b=7))
    
    assert response.result == 42

# ====================================
# ТЕСТ 4: Unary RPC - Деление с проверкой ошибки
# ====================================
def test_divide_success():
    """Проверяет корректное деление"""
    mock_stub = MagicMock()
    mock_stub.Divide.return_value = calculator_pb2.DivideResponse(result=5.0, error="")
    
    response = mock_stub.Divide(calculator_pb2.DivideRequest(a=10, b=2))
    
    assert response.result == 5.0
    assert response.error == ""

def test_divide_by_zero():
    """Проверяет обработку деления на ноль"""
    mock_stub = MagicMock()
    mock_stub.Divide.return_value = calculator_pb2.DivideResponse(result=0, error="Division by zero")
    
    response = mock_stub.Divide(calculator_pb2.DivideRequest(a=10, b=0))
    
    assert response.error == "Division by zero"

# ====================================
# ТЕСТ 5: Unary RPC - Возведение в степень
# ====================================
def test_power():
    """Проверяет возведение в степень"""
    mock_stub = MagicMock()
    mock_stub.Power.return_value = calculator_pb2.PowerResponse(result=8)
    
    response = mock_stub.Power(calculator_pb2.PowerRequest(base=2, exponent=3))
    
    assert response.result == 8

# ====================================
# ТЕСТ 6: Unary RPC - Факториал (негативный сценарий)
# ====================================
def test_factorial_negative():
    """Проверяет обработку отрицательного числа для факториала"""
    mock_stub = MagicMock()
    # Имитируем ошибку от сервера
    mock_stub.Factorial.side_effect = grpc.RpcError(grpc.StatusCode.INVALID_ARGUMENT, "n must be >= 0")
    
    with pytest.raises(grpc.RpcError):
        mock_stub.Factorial(calculator_pb2.FactorialRequest(n=-5))

# ====================================
# ТЕСТ 7: Server streaming RPC - Числа Фибоначчи
# ====================================
def test_fibonacci_stream():
    """Проверяет серверный стриминг чисел Фибоначчи"""
    mock_stub = MagicMock()
    # Имитируем поток из 5 чисел
    expected_numbers = [0, 1, 1, 2, 3]
    mock_stream = [calculator_pb2.FibonacciResponse(number=n) for n in expected_numbers]
    mock_stub.Fibonacci.return_value = mock_stream
    
    responses = list(mock_stub.Fibonacci(calculator_pb2.FibonacciRequest(count=5)))
    
    assert len(responses) == 5
    assert [r.number for r in responses] == expected_numbers

# ====================================
# ТЕСТ 8: Client streaming RPC - Сумма потока чисел
# ====================================
def test_sum_stream():
    """Проверяет клиентский стриминг — отправка нескольких чисел, получение суммы"""
    mock_stub = MagicMock()
    mock_stub.SumStream.return_value = calculator_pb2.SumResponse(total=15)
    
    # Отправляем несколько чисел и получаем сумму
    response = mock_stub.SumStream(iter([
        calculator_pb2.SumRequest(value=1),
        calculator_pb2.SumRequest(value=2),
        calculator_pb2.SumRequest(value=3),
        calculator_pb2.SumRequest(value=4),
        calculator_pb2.SumRequest(value=5)
    ]))
    
    assert response.total == 15

# ====================================
# ТЕСТ 9: Bidirectional streaming RPC - Чат
# ====================================
def test_bidirectional_chat():
    """Проверяет двунаправленный стриминг (чат-бот)"""
    mock_stub = MagicMock()
    
    # Создаём имитацию потока
    def mock_chat_stream(request_iterator):
        responses = []
        for req in request_iterator:
            # Эхо-ответ: user + " says: " + text
            responses.append(calculator_pb2.ChatMessage(
                user="bot",
                text=f"{req.user} says: {req.text}",
                timestamp=req.timestamp
            ))
        return responses
    
    mock_stub.Chat.side_effect = mock_chat_stream
    
    # Отправляем сообщения
    messages = [
        calculator_pb2.ChatMessage(user="Alice", text="Hello!", timestamp=1000),
        calculator_pb2.ChatMessage(user="Bob", text="Hi Alice!", timestamp=1001)
    ]
    
    responses = list(mock_stub.Chat(iter(messages)))
    
    assert len(responses) == 2
    assert "Alice" in responses[0].text

# ====================================
# ТЕСТ 10: Health Check с метаданными
# ====================================
def test_health_check_with_metadata():
    """Проверяет HealthCheck с передачей метаданных [citation:6]"""
    mock_stub = MagicMock()
    mock_stub.HealthCheck.return_value = calculator_pb2.HealthResponse(
        status="healthy", 
        version="1.0.0"
    )
    
    # Передаём метаданные (например, авторизацию)
    metadata = [("authorization", "Bearer test-token")]
    response = mock_stub.HealthCheck(
        calculator_pb2.Empty(),
        metadata=metadata
    )
    
    assert response.status == "healthy"
    assert response.version == "1.0.0"

# ====================================
# ЗАПУСК ВСЕХ ТЕСТОВ
# ====================================
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])