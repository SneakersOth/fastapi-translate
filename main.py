# app.py
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import unicodedata

app = FastAPI()

# -------------------------------
# 번역 코드 (사용자 제공)
area = "\u119E"  # 아래아

zaumgoon = {
    "ᄡ": "ㄲ", "ᄢ": "ㄸ", "ᄣ": "ㅃ", "ᄧ": "ㅉ",
    "ᄭ": "ㄲ", "ᄯ": "ㄸ",
}

CHOSEONG = {"ㄱ":"ᄀ","ㄴ":"ᄂ","ㄷ":"ᄃ","ㄹ":"ᄅ","ㅁ":"ᄆ",
            "ㅂ":"ᄇ","ㅅ":"ᄉ","ㅇ":"ᄋ","ㅈ":"ᄌ","ㅊ":"ᄎ",
            "ㅋ":"ᄏ","ㅌ":"ᄐ","ㅍ":"ᄑ","ㅎ":"ᄒ","ㄲ":"ᄁ",
            "ㄸ":"ᄄ","ㅃ":"ᄈ","ㅆ":"ᄊ","ㅉ":"ᄍ","ㆁ":"ᄋ"}

JUNGSEONG = {"ㅏ":"ᅡ","ㅓ":"ᅥ","ㅗ":"ᅩ","ㅜ":"ᅮ","ㅡ":"ᅳ","ㅣ":"ᅵ"}

JONGSEONG = {"ㄱ":"ᆨ","ㄴ":"ᆫ","ㄷ":"ᆮ","ㄹ":"ᆯ","ㅁ":"ᆷ",
             "ㅂ":"ᆸ","ㅅ":"ᆺ","ㅇ":"ᆼ","ㅈ":"ᆽ","ㅊ":"ᆾ",
             "ㅋ":"ᆿ","ㅌ":"ᇀ","ㅍ":"ᇁ","ㅎ":"ᇂ","ㆁ":"ᇰ"}

DOUBLE = {("ㄱ","ㅅ"):"ᆪ",("ㄴ","ㅈ"):"ᆬ",("ㄴ","ㅎ"):"ᆭ",
          ("ㄹ","ㄱ"):"ᆰ",("ㄹ","ㅁ"):"ᆱ",("ㄹ","ㅂ"):"ᆲ",
          ("ㄹ","ㅅ"):"ᆳ",("ㄹ","ㅌ"):"ᆴ",("ㄹ","ㅍ"):"ᆵ",
          ("ㄹ","ㅎ"):"ᆶ",("ㅂ","ㅅ"):"ᆹ"}

def handle(text):
    return "".join(zaumgoon.get(ch,ch) for ch in text)

def convert(text):
    text = unicodedata.normalize("NFD", text)
    text = handle(text)
    text = text.replace(area,"ㅏ")
    result = ""
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in CHOSEONG:
            result += CHOSEONG[ch]
            i += 1
            if i < len(text) and text[i] in JUNGSEONG:
                result += JUNGSEONG[text[i]]
                i += 1
                if (i+1 < len(text) and text[i] in JONGSEONG and
                    text[i+1] in JONGSEONG and (text[i],text[i+1]) in DOUBLE):
                    result += DOUBLE[(text[i],text[i+1])]
                    i += 2
                elif i < len(text) and text[i] in JONGSEONG:
                    result += JONGSEONG[text[i]]
                    i += 1
        else:
            result += ch
            i += 1
    return unicodedata.normalize("NFC", result)

def remove(text):
    result = ""
    for ch in text:
        code = ord(ch)
        if 0xAC00 <= code <= 0xD7A3:
            index = code - 0xAC00
            jong = index % 28
            if jong == 21:
                result += chr(code - jong)
            else:
                result += ch
        else:
            result += ch
    return result

def changeup(text):
    text = convert(text)
    text = text.replace(" ","")
    text = remove(text)
    return text
# -------------------------------

# 요청 모델
class TranslateRequest(BaseModel):
    text: str

# HTML 바로 제공
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    html_content = """
    <!DOCTYPE html>
    <html lang="ko">
    <head>
        <meta charset="UTF-8">
        <title>간단 번역 테스트</title>
    </head>
    <body>
        <h1>간단 번역기 테스트</h1>
        <textarea id="input" rows="4" cols="50" placeholder="여기에 입력"></textarea><br>
        <button id="btn">번역</button>
        <h3>결과:</h3>
        <div id="output" style="white-space: pre-wrap; border: 1px solid #ccc; padding: 10px;"></div>
        <script>
        document.getElementById("btn").addEventListener("click", function() {
            const text = document.getElementById("input").value;
            fetch("/translate", {
                method: "POST",
                headers: {"Content-Type":"application/json"},
                body: JSON.stringify({text: text})
            })
            .then(res => res.json())
            .then(data => { document.getElementById("output").innerText = data.result; })
            .catch(err => console.error("오류 발생:", err));
        });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

# 번역 API
@app.post("/translate")
def translate(req: TranslateRequest):
    result = changeup(req.text)
    return {"result": result}
