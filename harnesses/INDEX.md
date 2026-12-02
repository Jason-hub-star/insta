# 작업 하네스와 스킬

| 필요할 때 | 시작점 |
|---|---|
| 공개 인스타그램 계정을 게시물별로 조사할 때 | [인스타 원본 대조 하네스](instagram-profile-inventory.md) |
| 기존 시안과 비교하고 사진·문구·로고를 검수할 때 | [피드 도감 검수 스킬](../.agents/skills/feed-catalog-review/SKILL.md) |
| 진입 문서, 링크, 스킬 목록을 옮기거나 갱신할 때 | [프로젝트 인덱스 검수 스킬](../.agents/skills/repo-index-check/SKILL.md) |

`make index-check`는 이 프로젝트만 받아도 실행된다. 공유 도구가 설치된 Mac에서는 `make harness-doctor`로 공용 카탈로그, `make harness-compare`로 조사 하네스와 도감 검수 스킬 사본을 점검한다.

## 공유 자산에서 적용한 내용

- `jason-agent-harness-template`의 `doc-health-audit`, `repo-asset-hygiene-gate`에서 진입 문서 도달성, 실제 파일 경로, 스킬 목록을 함께 검증하는 항목을 적용했다. 위치가 달라진 도감·조사 링크와 빈 작업 사본에서의 접근을 체크한다. [프로젝트 인덱스 검사](../검증/check_index.py)
- `agent-knowledge`의 `source-transitions-dev` 카드에서 작업 결과를 한눈에 알리는 원칙을 가져왔다. 사진 폴더를 고르면 실제로 추가한 사진 수와 건너뛴 파일 수를 확인할 수 있다. 기존 화면 상태와 검사를 사용한다. [폴더 선택 검사](../검증/test_feed_sequences.py)
- `source-agent-desktop`의 관찰·조작·결과 재확인 방식은 기존 Mac 검수 흐름에서 이미 사용한다. 별도 실행 도구는 필요한 작업이 생길 때 검토한다.
