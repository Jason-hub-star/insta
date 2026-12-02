# 인스타그램 피드 원본 대조

한 계정의 피드 전체를 조사해 다른 브랜드가 재사용할 편집 방식을 찾을 때 쓴다. 사진 원본을 다시 싣지 않아도 게시물 주소와 관찰한 면을 통해 결과를 검증할 수 있다.

1. 요청받은 브라우저 프로필과 로그인 계정을 확인한다. 메인 그리드와 릴스 전용 탭 중 어느 범위를 세는지 정하고 프로필에 표시된 게시물 수와 확인일을 적는다.
2. 화면을 넘기며 게시물 고유 ID·표시 계정·형식을 모은다. 끝에서 다시 읽어 늦게 열리는 항목까지 포함하고, 두 번째 목록은 앞뒤 화면이 겹치게 확인한다. 표시 수와 고유 ID가 다르면 차이를 남긴다.
3. 원문 캡션을 확인한 항목, 직접 본 표지, 캐러셀 안쪽 장, 자동 문자 위치를 구분한다. 그리드에 등장하는 타 계정 글은 실제 작성자를 유지한다. 공용으로 여는 원본 페이지에서 자료를 얻지 못하면 정상적으로 열린 자료가 증명하는 범위만 적는다.
4. 게시물의 질문, 비교하거나 확인할 정보, 사진과 글자 배치를 각각 다른 필드에 담는다. 다른 브랜드에 적용할 때는 자체 제목과 교체할 사진을 제안하고 기존 도감 카드와 연결한다.
5. 게시물 대장과 검색 화면의 고유 ID 집합을 비교한다. 원문 링크, 공동 노출 계정, 직접 관찰과 자동 추정 표시, 휴대폰 검색, 로컬 저장 후 다시 열기를 확인한다. JSONL은 실제 줄바꿈으로 읽어 캡션 안의 유니코드 줄 구분 문자도 보존한다.

## 최소 검증

UTF-8 CSV에 ‘게시물 ID’, ‘원본 링크’가 있다면 아래 코드를 CSV 경로와 프로필 표시 수를 인자로 실행한다. 차이는 조사 결과로 출력한다. 중복과 링크 불일치는 오류로 처리한다.

```python
import csv
import re
import sys
from urllib.parse import urlparse

with open(sys.argv[1], encoding="utf-8-sig", newline="") as source:
    rows = list(csv.DictReader(source))
ids = [row["게시물 ID"] for row in rows]
assert ids and len(ids) == len(set(ids)), "게시물 ID 중복 또는 빈 대장"
for post_id, row in zip(ids, rows):
    link = urlparse(row["원본 링크"])
    assert link.scheme == "https" and link.hostname in {"instagram.com", "www.instagram.com"}
    assert re.fullmatch(r"/(?:p|reel)/" + re.escape(post_id) + r"/?", link.path)
print(f"고유 원본 {len(ids)}건, 프로필 표시 수와 차이 {int(sys.argv[2]) - len(ids)}건")
```
