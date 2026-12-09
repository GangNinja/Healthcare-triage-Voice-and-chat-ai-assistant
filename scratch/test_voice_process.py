import time
import asyncio
from main import voice_process
from fastapi import Request

async def test():
    req = Request({
        'type': 'http',
        'method': 'POST',
        'url': 'http://localhost/voice/process',
        'headers': []
    })
    # Mocking form data
    async def mock_form():
        return {'CallSid': '123', 'SpeechResult': 'I have a terrible headache', 'From': '+1234567'}
    req.form = mock_form
    
    start = time.time()
    res = await voice_process(req)
    print('Time:', time.time()-start)
    print(res.body.decode())

asyncio.run(test())
