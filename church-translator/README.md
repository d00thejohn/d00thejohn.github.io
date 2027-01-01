# Church Translator

https://d00thejohn.github.io/church-translator/

- `index.html`: 앱 전체
- `news.json`: 앱의 "새 소식"에 나오는 내용. 날짜별로 한국어와 영어가 함께 들어 있습니다.
- `window.webp`: 첫 화면의 스테인드글라스. `tools/window.py`가 계산으로 그립니다(`python3 tools/window.py 1.2 big.png` 후 2400×944 WebP로 줄임). 앱 아이콘은 `python3 tools/window.py 1.2 icon.png icon`.
- `faq.html`: 자주 묻는 질문(한국어, 영어). 앱 안에서 열리고, 주소로 따로 보낼 수도 있습니다. `faq.html#together`는 스트리밍, `faq.html#words`는 단어장으로 바로 갑니다.
- `listen.html`: 스트리밍에 접속한 분의 화면. 번역하는 기기에서 음성과 자막을 WebRTC로 바로 받습니다. 두 기기가 서로 찾을 때만 무료 공개 서버(PeerJS)를 거칩니다. 키와 마이크는 쓰지 않습니다. 듣는 분이 언어를 고르면 번역하는 기기가 그 언어의 번역을 하나 더 엽니다(한 번에 다섯 언어까지).
- 열린 스트리밍 목록: 목록을 두는 서버는 없습니다. 스트리밍마다 같은 공개 서버에서 정해진 이름 열두 개(`kmcr-1`~`kmcr-12`) 가운데 하나를 잡고, 찾는 쪽이 그 이름들에 물어봅니다.
- `qr.png`: 앱 주소가 담긴 QR 코드. 앱의 설정에서 보거나 보내고, 인쇄해서 쓸 수도 있습니다.
- `tools/publish.py`: 업데이트를 공개하는 도구. 공개할 때마다 새 기능을 오늘 날짜로 `news.json`에 기록합니다.

업데이트는 항상 이 도구로 공개합니다. 그래야 새 소식에 빠짐없이 기록됩니다.

    python3 church-translator/tools/publish.py "커밋 메시지" --ko "새 기능 한 문장" --en "The same in English"

사용자에게 알릴 필요가 없는 작은 수정은 `--ko`, `--en` 대신 `--quiet`를 씁니다.
