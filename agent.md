# Agent Handoff

이 폴더는 제4회 성균관대학교 AI 자율주행 경진대회 SW 부문 준비 워크스페이스다. 새 Codex 세션은 이 파일을 먼저 읽고, 자세한 전체 문맥은 `CODEX_CONTEXT.md`를 이어서 읽으면 된다.

## 2026-06-23 Latest Do-Not-Forget Notes

- 현재 작업 루트는 Windows의 `C:\Users\user\Desktop\autonomousdriving-work\autonomousdriving`이다.
- 실제 실행 코드는 `competition_code/` 아래에 있다. 예전 교육 코드/문서 설명과 헷갈리지 말 것.
- 공식 기준 Python은 3.9.13이며, 현재 권장 가상환경은 `competition_code/.venv39`이다.
- `competition_code/.venv39`에서 `opencv-python`, `numpy`, `pyserial`, `rplidar-roboticia`, `pymupdf`, `pillow`, `pypdf`가 설치되어 있다.
- 검증 완료:
  - `.\.venv39\Scripts\python.exe -m unittest discover -s tests`: 8 tests OK.
  - `.\.venv39\Scripts\python.exe run_autodrive.py --dry-run --no-start-wait --duration 1 --no-lidar`: OK.
  - Arduino Mega 2560 firmware compile/upload: OK.
- 설치 완료:
  - Python 3.9.13.
  - PyCharm Community Edition 2025.2.6.1.
  - Arduino IDE 2.3.8.
  - Arduino CLI 1.5.1.
  - Arduino AVR Boards `arduino:avr@1.8.8`.
- 현재 하드웨어 인식:
  - Arduino Mega 2560: `COM3`.
  - Arduino firmware uploaded, serial response verified: `READY AUTODRIVE`, `PONG`, `OK STOP`.
  - Logitech C920 camera: OpenCV camera index `1`.
  - Integrated camera: OpenCV camera index `0`.
  - Silicon Labs CP210x driver is installed. LiDAR actual COM port still needs confirmation after plugging in LiDAR.
- Local runtime config:
  - `competition_code/config.local.json` exists and is ignored by git.
  - Current values: Arduino `COM3`, LiDAR placeholder `COM4`, camera index `1`.
- Git ignore was updated to ignore `.venv*/` and `competition_code/config.local.json`.

## PDF Re-Review Findings To Keep In Mind

- PDF review was re-run on 2026-06-23. All 11 PDFs, 356 pages rendered under `tmp/pdfs/`.
- Contact sheets are under `tmp/pdfs/contact_sheets/`; manifest is `tmp/pdfs/manifest.txt`.
- Important gaps between documents and current code:
  - LiDAR sector calibration is not guaranteed. Current code assumes front sector `(335, 25)`, left `(260, 335)`, right `(25, 100)`. Put an object physically in front of the car and confirm the actual angle before real obstacle runs.
  - Obstacle mission timing is based on passing lap timers from M1 to M3. The code controls driving but does not judge lap-timer success or timing.
  - Signal-light mission can be run after obstacle mission, and standalone signal-light handling has a 1 minute 30 second time penalty condition in the rule meeting material. The code does not track mission scoring/time penalties.
  - Parking mission requires reverse perpendicular parking between two parked cars, staying stopped for 3-5 seconds, then exiting so at least one front wheel crosses the opposite OUT line. Current parking code is only a timed open-loop sequence.
  - Before powering motors, verify SMPS output is 12.0 V, motor-driver LEDs are on for all 3 drivers, steering motor wire colors/direction are correct, and the steering potentiometer/gear fixture is fixed.
  - Camera thresholds are not final. Tune C920 HSV/ROI values on the real track with `--show`.
  - Some config keys are currently unused or only partially reflected: `reverse_speed`, `clear_distance_mm`, `crosswalk_stop_hold_s`, `parking.hold_s`.

## Encoding Note

- `agent.md` and `CODEX_CONTEXT.md` are valid UTF-8. The earlier broken Korean rendering was caused by PowerShell/Codex tool output encoding, not by file corruption.
- If Korean looks broken in terminal output, verify with Python using UTF-8:
  - `$env:PYTHONIOENCODING='utf-8'`
  - `.\competition_code\.venv39\Scripts\python.exe -c "from pathlib import Path; print(Path('agent.md').read_text(encoding='utf-8')[:200])"`
- Do not "fix" these files by re-encoding from mojibake unless byte-level verification shows actual corruption.

## Current Root

경로: `/Users/psh/Desktop/활동/2_진행중/AI 자율주행 경진대회`

- `agent.md`: 압축/다음 세션용 진입 문서.
- `CODEX_CONTEXT.md`: 전체 파일 조사, 규정, PDF 내용, 코드, 환경, 검증 결과의 상세 기록.
- `01_규정_운영/`: 공식 규정, 룰미팅, 사전워크숍 PDF.
- `02_강의자료_환경_센서/`: 개발환경, Arduino, LiDAR, Camera 강의 PDF.
- `03_하드웨어_안전_디버깅/`: 하드웨어 연결, 배터리/SMPS 안전, 부품 디버깅 PDF.
- `SKKU_AI_AutoDriving_Competition/`: 원본 교육 코드와 설치 안내, Codex가 만든 `.venv`.
- `.codex_init/`: PDF 텍스트 추출본, 페이지 렌더링 PNG, contact sheet, 패키지 고정 목록.

## What Was Done

- 모든 원본 파일을 확인했다.
- PDF 11개, 총 356페이지를 전부 PNG로 렌더링했다.
- PDF별 contact sheet 11개를 만들고 시각 확인했다.
- 모든 PDF 텍스트를 `.codex_init/pdf_text/`에 추출했다.
- Python 보조 개발환경을 `SKKU_AI_AutoDriving_Competition/.venv`에 만들었다.
- `.venv`에서 `cv2`, `numpy`, `serial`, `matplotlib`, `rplidar.RPLidar` import 검증이 성공했다.
- 원본 PDF는 성격별 폴더로 정리했다. 삭제한 원본은 없다.

## Important Rule Facts

- 규정 충돌 시 `01_규정_운영/제4회 성균관대학교 AI자율주행경진대회(SW부문) 규정집_ver2.0.pdf`를 우선한다.
- 룰미팅 자료도 규정집 우선이라고 명시한다.
- 경기는 시간측정 경기와 미션수행 경기로 나뉜다.
- 미션수행에는 장애물 회피, 신호등, 수직 주차가 있다.
- 시간측정은 바깥쪽 차선 반시계 방향 2바퀴, 최종 기록은 주행 시간 + 페널티 시간.
- 시간측정 4분, 장애물 회피/신호등 4분, 수직 주차 4분.
- 각 경기 한 번의 기회가 주어진다.
- 출발신호 후 10초 내 출발하지 않으면 1회 재시도.
- SMPS 전압은 12.0V 지정, 승압 금지. 임의 승압 확인 시 실격 가능.
- 트랙 내 참가자는 최대 1명.
- 검차 때 설치/구성한 차량 상태를 모든 경기에서 유지해야 한다.
- 제공 하드웨어 구성품은 임의 개조, 교체, 분해 불가.

## Development Environment

공식 자료 기준:

- Windows 10 이상.
- Arduino IDE 2.3.6.
- Python 3.9.13.
- PyCharm 2022.1.4.
- LiDAR CP210x Windows Driver.
- Python 패키지: `opencv-python`, `numpy`, `matplotlib`, `pyserial`, `rplidar-roboticia`.

현재 로컬 보조 환경:

- 위치: `SKKU_AI_AutoDriving_Competition/.venv`.
- 고정 목록: `.codex_init/requirements-freeze.txt`.
- 설치 확인 버전:
  - `opencv-python==4.13.0.92`
  - `numpy==2.5.0`
  - `matplotlib==3.11.0`
  - `pyserial==3.5`
  - `rplidar-roboticia==0.9.5`
- 주의: 실제 하드웨어 실행은 Windows `COM*` 포트와 `cv2.CAP_DSHOW` 전제다. Mac `.venv`는 분석/보조 실행용이다.
- `SKKU_AI_AutoDriving_Competition` 폴더는 `.venv` 절대 경로 문제 때문에 함부로 이동하지 않는 것이 좋다. 이동해야 한다면 `.venv`를 새 위치에서 다시 만들어야 한다.

## PDF Locations

규정/운영:

- `01_규정_운영/제4회 성균관대학교 AI자율주행경진대회(SW부문) 규정집_ver2.0.pdf`
- `01_규정_운영/제4회_성균관대학교_AI자율주행경진대회_SW부문_룰미팅_ver2.1.pdf`
- `01_규정_운영/경진대회_사전워크숍.pdf`

강의자료:

- `02_강의자료_환경_센서/성균관대AI자율주행경진대회(SW)_강의자료_개발환경.pdf`
- `02_강의자료_환경_센서/성균관대AI자율주행경진대회(SW)_강의자료_아두이노.pdf`
- `02_강의자료_환경_센서/성균관대AI자율주행경진대회(SW)_강의자료_라이다.pdf`
- `02_강의자료_환경_센서/성균관대AI자율주행경진대회(SW)_강의자료_카메라.pdf`

하드웨어/안전/디버깅:

- `03_하드웨어_안전_디버깅/하드웨어 연결 추가 설명.pdf`
- `03_하드웨어_안전_디버깅/하드웨어 연결 추가 자료_2.pdf`
- `03_하드웨어_안전_디버깅/배터리 및 SMPS 안전교육.pdf`
- `03_하드웨어_안전_디버깅/부품 고장 디버깅 방법.pdf`

## Code Locations

- 설치 안내: `SKKU_AI_AutoDriving_Competition/설치파일/설치프로그램.txt`.
- 환경 확인: `SKKU_AI_AutoDriving_Competition/교육코드/01_Environment_Setting`.
- Arduino 실습: `SKKU_AI_AutoDriving_Competition/교육코드/02_Arduino`.
- LiDAR 실습: `SKKU_AI_AutoDriving_Competition/교육코드/03_LiDAR`.
- OpenCV/Camera 실습: `SKKU_AI_AutoDriving_Competition/교육코드/04_OpenCVTest`.

## Generated Artifacts

- PDF 텍스트: `.codex_init/pdf_text/*.txt`.
- PDF 페이지 이미지: `.codex_init/pdf_pages/<문서명>/page-*.png`.
- PDF contact sheet: `.codex_init/pdf_contact_sheets/*_contact.png`.
- Python 패키지 고정 목록: `.codex_init/requirements-freeze.txt`.

## Cautions

- 원본 PDF와 교육 코드는 보존 대상이다.
- `.DS_Store`와 `Thumbs.db`는 OS 메타/캐시 파일이다.
- `frame_grabber.exe`는 Windows GUI 실행 파일이라 Mac에서 실행하지 않았다.
- 실제 카메라, Arduino, LiDAR, 모터 하드웨어 실행은 아직 하지 않았다.
- 이후 작업에서 규정/전략을 다룰 때는 룰미팅 그림 자료와 규정집 심사표를 함께 확인해야 한다.
