import pytest
from pydantic import ValidationError
from app.schemas.api import RegisterIn,VerifyIn,CommentIn

def test_register_rejects_short_password():
    with pytest.raises(ValidationError): RegisterIn(full_name='Test User',email='test@example.com',password='short')
def test_register_rejects_invalid_email():
    with pytest.raises(ValidationError): RegisterIn(full_name='Test User',email='not-an-email',password='long-enough-password')
def test_verify_rejects_short_answer():
    with pytest.raises(ValidationError): VerifyIn(title='Test',answer_text='too short')
def test_comment_length():
    with pytest.raises(ValidationError): CommentIn(body='')
