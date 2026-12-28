# Agent Harness

Codex와 Claude Code가 같은 작업 목표와 검증 기준을 공유하기 위한 개인 개발 저장소다.

## 시작 순서

1. 이 저장소만 작업 디렉토리로 연다. 개인·회사 폴더 전체를 개발 도구에 한꺼번에 연결하지 않는다.
2. [현재 상태](docs/STATUS.md)에서 마지막 검증 결과를 확인하고 [작업 목록](docs/BACKLOG.md)에서 다음 완료 조건을 확인한다.
3. 첫 실험은 합성 표 한 개로 시작한다. 제품 유료 API, 고객 데이터, 운영 DB, 외부 배포는 기본 범위에서 제외한다.

## 기록 원칙

작업 종료 시 변경 내용, 실행한 검증과 결과, 미확인 사항, 다음 행동을 갱신한다. 공통 지침은 [AGENTS.md](AGENTS.md)에 두고 Claude Code는 [CLAUDE.md](CLAUDE.md)를 통해 참조한다.

## v0.1 전체 검증

macOS 호스트에서 `/usr/bin/python3`과 `sandbox-exec`를 사용할 수 있어야 한다. 저장소 루트에서 다음 두 명령을 실행한다. 전체 검증은 두 명령이 모두 종료 코드 0으로 끝나야 통과한다.

```sh
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 -m unittest discover -s tests -p test_run_offline.py -v

/bin/sh examples/verify_energy.sh
```

첫 명령은 Mock 2개와 macOS 통합 테스트 4개로 실행기, 파일 쓰기 경계, 루프백 TCP·UDP 차단을 검증한다. 두 번째 명령은 합성 CSV의 정답 일치, 반복 결과 일치, 원본 보존, 입력 명령 무시를 확인하고 임시 디렉토리에 Markdown 보고서 한 개를 남긴다. 중첩 샌드박스 때문에 통합 테스트를 실행할 수 없으면 `BLOCKED`로 기록한다.

v0.1은 공통 지침, 오프라인 실행기, 합성 CSV 최소 예제와 도구 간 재현까지 검증했다. 제품 파일럿은 별도 저장소 범위다. [검증 결과와 한계](docs/STATUS.md)
