from app.services.rag import chunks

def test_chunks_empty_text():
    assert chunks('   ') == []

def test_chunks_short_text():
    assert chunks('A short evidence passage.') == ['A short evidence passage.']

def test_chunks_long_text_overlap():
    text = 'x' * 2500
    result = chunks(text, size=1000, overlap=100)
    assert len(result) == 3
    assert result[0][-100:] == result[1][:100]
