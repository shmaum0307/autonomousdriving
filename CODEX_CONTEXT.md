# AI 자율주행 경진대회 Codex Context

작성일: 2026-06-23  
대상 폴더: `/Users/psh/Desktop/활동/2_진행중/AI 자율주행 경진대회`

이 문서는 이 폴더를 이후 Codex 세션에서 바로 이어받기 위한 사실 기반 정리다. 원본 PDF와 교육 코드는 보존했고, PDF 렌더링/텍스트 추출/환경 세팅 산출물은 `.codex_init`과 `SKKU_AI_AutoDriving_Competition/.venv`에 따로 만들었다. 2026-06-23 세션 말미에 PDF 11개는 성격별 폴더로 정리했고, 다음 세션 진입용 `agent.md`를 루트에 추가했다.

## 2026-06-23 Windows Setup And PDF Review Update

현재 활성 작업 루트:

- `C:\Users\user\Desktop\autonomousdriving-work\autonomousdriving`

실제 실행 코드:

- `competition_code/`
- 진입점: `competition_code/run_autodrive.py`
- 로컬 설정: `competition_code/config.local.json` (git ignored)

설치 및 검증된 개발환경:

- Python 3.9.13 installed through winget.
- Primary virtual environment: `competition_code/.venv39`.
- Also present: `competition_code/.venv` for Python 3.12, but use `.venv39` for official-material compatibility.
- Installed Python packages in `.venv39`: `opencv-python`, `numpy`, `pyserial`, `rplidar-roboticia`, `pymupdf`, `pillow`, `pypdf`.
- PyCharm Community Edition 2025.2.6.1 installed.
- Arduino IDE 2.3.8 installed.
- Arduino CLI 1.5.1 installed at `C:\Program Files\Arduino CLI\arduino-cli.exe`.
- Arduino AVR Boards `arduino:avr@1.8.8` installed.
- Silicon Labs CP210x driver installed. Driver registration was verified with `silabser.inf`; actual LiDAR COM port still needs confirmation after connecting the LiDAR.

Verified commands:

```powershell
cd C:\Users\user\Desktop\autonomousdriving-work\autonomousdriving\competition_code
.\.venv39\Scripts\python.exe -m unittest discover -s tests
.\.venv39\Scripts\python.exe run_autodrive.py --dry-run --no-start-wait --duration 1 --no-lidar
```

Both passed. Arduino Mega 2560 firmware also compiled and uploaded.

Current detected hardware:

- Arduino Mega 2560: `COM3`.
- Arduino firmware upload succeeded.
- Arduino serial handshake verified:
  - `READY AUTODRIVE`
  - `PING` -> `PONG`
  - `STOP` -> `OK STOP left=0 right=0 steer=0 ...`
- Logitech C920 HD Pro Webcam: OpenCV camera index `1`.
- Integrated camera: OpenCV camera index `0`.
- `competition_code/config.local.json` currently sets Arduino `COM3`, LiDAR placeholder `COM4`, camera index `1`.

Latest PDF visual QA:

- On 2026-06-23, all 11 PDFs were rendered again: 356 pages total.
- New render output: `tmp/pdfs/`.
- Contact sheets: `tmp/pdfs/contact_sheets/`.
- Manifest: `tmp/pdfs/manifest.txt`.
- This second render was created because prior shell display made Korean look broken. The PDFs themselves rendered correctly.

Critical rule/hardware/code gaps found during PDF image review:

- LiDAR sector calibration is not guaranteed by the current config. Code assumes front `(335, 25)`, left `(260, 335)`, right `(25, 100)`. The LiDAR lecture material shows the angle frame depends on physical orientation. Before obstacle driving, put an object in front/left/right and confirm measured angles.
- Obstacle mission success is tied to lap timers M1 through M3. The current code controls obstacle avoidance but does not detect lap-timer passage, compute mission time, or judge scoring success.
- Signal-light mission can be separate from obstacle mission, with rule-meeting material mentioning a 1 minute 30 second time condition/penalty in the standalone path. The current code stops/releases on light color but does not track scoring time.
- Parking mission requires reverse perpendicular parking between two parked cars, a 3-5 second stop, then exiting across the opposite OUT line. Current parking behavior is a timed open-loop sequence and does not visually confirm slot alignment, parked cars, stop duration correctness, or OUT-line crossing.
- Real-car safety checks must be done outside code:
  - Confirm SMPS output is 12.0 V.
  - Do not wire with battery/motor power already on.
  - Confirm all 3 motor-driver LEDs turn on.
  - Confirm steering motor wire color/direction before driving.
  - Confirm steering potentiometer/gear fixture is physically fixed.
- Camera thresholds are not competition-ready. Tune HSV/ROI values on the real track using C920 index `1` and `--show`.
- Some config values are present but unused or only partially used: `reverse_speed`, `clear_distance_mm`, `crosswalk_stop_hold_s`, `parking.hold_s`.

Encoding/rendering note:

- `agent.md` and `CODEX_CONTEXT.md` are valid UTF-8 files.
- Earlier broken Korean output came from PowerShell/Codex tool output encoding, not from actual file corruption.
- Byte check showed UTF-8 bytes; Python `read_text(encoding='utf-8')` reads the files correctly.
- If terminal output breaks Korean, use:

```powershell
$env:PYTHONIOENCODING='utf-8'
.\competition_code\.venv39\Scripts\python.exe -c "from pathlib import Path; print(Path('CODEX_CONTEXT.md').read_text(encoding='utf-8')[:300])"
```

Do not rewrite these documents based only on mojibake shown by `Get-Content`.

## Workspace Snapshot

- 목적: 제4회 성균관대학교 AI 자율주행 경진대회 SW 부문 준비 자료와 교육 코드 모음.
- 주요 자료: 규정집, 룰미팅, 사전워크숍, 개발환경, 아두이노, 라이다, 카메라, 하드웨어 연결, 안전교육, 고장 디버깅 PDF. 현재 PDF는 `01_규정_운영`, `02_강의자료_환경_센서`, `03_하드웨어_안전_디버깅`에 정리되어 있다.
- 코드 묶음: `SKKU_AI_AutoDriving_Competition/교육코드` 아래 Python, Arduino `.ino`, 라이다 실행 파일, 예제 이미지.
- Git 상태: `SKKU_AI_AutoDriving_Competition`은 git 저장소가 아니다.
- 총 원본 파일: 의미 있는 파일 32개 + 시스템 메타 파일 `.DS_Store` 3개 + `Thumbs.db` 1개.
- PDF: 11개, 총 356페이지. 모든 페이지를 PNG로 렌더링했고 문서별 contact sheet를 생성해 시각 확인했다.
- 개발환경: 원 자료는 Windows 기준이다. 현재 Mac에는 보조 분석/실행용 `.venv`를 만들고 Python 패키지 import 검증까지 완료했다.

## Folder Map

- `./`
  - `.DS_Store`: macOS Finder 메타 파일.
  - `agent.md`: 압축/다음 세션용 진입 문서.
  - `CODEX_CONTEXT.md`: 이 문서.
  - `.codex_init/`: Codex가 만든 분석 산출물. 원본이 아니라 재생성 가능한 보조 자료.
- `./01_규정_운영/`
  - 공식 규정집, 룰미팅 자료, 사전워크숍 자료.
- `./02_강의자료_환경_센서/`
  - 개발환경, Arduino, LiDAR, Camera 강의자료.
- `./03_하드웨어_안전_디버깅/`
  - 하드웨어 연결, 배터리/SMPS 안전교육, 부품 고장 디버깅 자료.
- `./.codex_init/pdf_text/`
  - 각 PDF의 `pdftotext -layout` 추출본.
- `./.codex_init/pdf_pages/`
  - PDF 모든 페이지 PNG 렌더링. 총 356개.
- `./.codex_init/pdf_contact_sheets/`
  - PDF별 전체 페이지 썸네일 이미지 11개.
- `./.codex_init/requirements-freeze.txt`
  - 현재 `.venv` 패키지 고정 목록.
- `./SKKU_AI_AutoDriving_Competition/`
  - 교육 코드와 설치 안내.
  - `.venv/`: Codex가 만든 로컬 Python 환경. 의존성 import 검증 완료.
- `./SKKU_AI_AutoDriving_Competition/설치파일/`
  - `설치프로그램.txt`: 설치 링크와 지정 버전.
- `./SKKU_AI_AutoDriving_Competition/교육코드/`
  - `01_Environment_Setting`: 환경 확인 예제.
  - `02_Arduino`: Arduino 실습 및 Python 시리얼 통신 예제.
  - `03_LiDAR`: RPLIDAR 실습 코드와 Windows 실행 파일.
  - `04_OpenCVTest`: 카메라/OpenCV 실습 코드와 예제 이미지.

## Generated Codex Artifacts

- PDF 텍스트 추출: `.codex_init/pdf_text/*.txt`.
- PDF 페이지 렌더링: `.codex_init/pdf_pages/<문서명>/page-*.png`.
- PDF contact sheet: `.codex_init/pdf_contact_sheets/*_contact.png`.
- 패키지 고정 목록: `.codex_init/requirements-freeze.txt`.
- 로컬 Python 환경: `SKKU_AI_AutoDriving_Competition/.venv`.

렌더링 확인 결과: 모든 PDF의 페이지 수와 렌더링 PNG 수가 일치했다. 렌더링된 PDF 페이지 수는 총 356개다.

## Development Environment

공식 자료 기준 환경:

- OS: Windows 10 이상 기준.
- Arduino IDE: 2.3.6 버전 설치 지시.
- Python: 3.9.13 버전 설치 지시.
- PyCharm: 2022.1.4 버전 설치 지시.
- LiDAR: CP210x Windows 드라이버 설치 지시.
- 주요 Python 패키지: `opencv-python`, `numpy`, `matplotlib`, `pyserial`, `rplidar-roboticia`.
- 하드웨어 포트 예시: Arduino `COM7`, LiDAR `COM4`, `COM6`, `COM8` 등이 코드와 자료에 등장한다.

현재 Mac 보조 환경:

- 위치: `SKKU_AI_AutoDriving_Competition/.venv`.
- Python: 로컬 `python3` 기반 venv.
- 설치 및 import 검증 완료:
  - `opencv-python==4.13.0.92`
  - `numpy==2.5.0`
  - `matplotlib==3.11.0`
  - `pyserial==3.5`
  - `rplidar-roboticia==0.9.5`
- 주의: 실제 하드웨어 코드는 Windows `COM*` 포트와 `cv2.CAP_DSHOW`를 전제로 하므로 Mac에서 그대로 주행 장치 실행은 불완전하다. Mac `.venv`는 코드 분석, 일부 이미지 처리, import 검증용으로 보는 것이 맞다.

## Official And Rule PDFs

### `01_규정_운영/제4회 성균관대학교 AI자율주행경진대회(SW부문) 규정집_ver2.0.pdf`

- 15페이지.
- 문서 성격: 공식 규정집. 룰미팅 자료에도 "배포될 한글 파일 규정집을 우선시함"이라고 되어 있어 규정 충돌 시 이 문서를 우선 확인해야 한다.
- 구성: 표지, 목차, 기본 규칙, 경기 방식, 트랙/맵 이미지, 심사표.
- 경기 기본:
  - 제공 트랙에서 자율주행.
  - 경기는 시간측정 경기와 미션수행 경기로 나뉜다.
  - 미션수행에는 장애물 회피, 신호등, 수직 주차 미션이 있다.
  - 각 경기 점수를 합산해 순위를 정한다.
- 중요한 제약:
  - 검차 때 설치/구성된 차량 상태를 모든 경기에서 유지해야 한다.
  - 제공 하드웨어 구성품은 임의 개조, 교체, 분해 불가.
  - SMPS 전압은 12.0V 지정, 승압 금지. 임의 승압 확인 시 실격 가능.
  - 트랙 내 참가자는 최대 1명.
  - 출발선 위치 후 2분 이내 출발 준비 완료. 이후 심판이 임의 출발 신호 가능.
- 시각 확인: p.9~p.11에 트랙/경기장 이미지, p.13~p.15에 심사표/배점표가 있다.

### `01_규정_운영/제4회_성균관대학교_AI자율주행경진대회_SW부문_룰미팅_ver2.1.pdf`

- 43페이지.
- 문서 성격: 룰미팅 설명 자료. 이해 보조용이며 규정집 우선.
- 핵심 구조:
  - 공지.
  - 기본 규정.
  - 시간측정 경기.
  - 미션수행 경기.
  - Q&A.
- 기본 규정:
  - 트랙 중앙에 주차 구간이 있다.
  - 경로는 두 개 차선으로 이루어지며 바깥쪽 차선을 반시계 방향으로 주행한다.
  - 시간측정 경기 4분, 장애물 회피/신호등 경기 4분, 수직 주차 경기 4분.
  - 한 팀당 각 경기 한 번의 기회.
  - 출발신호 이후 10초 이내 출발하지 않으면 1회 재시도 기회.
- 시간측정 경기:
  - 출발 신호와 함께 랩타이머를 통과하는 시점부터 측정.
  - 바깥쪽 차선을 따라 반시계 방향 2바퀴 주행.
  - 최종 기록은 2바퀴 주행 시간 + 페널티 시간.
  - 4분 초과 시 주행 거리로 점수 산정.
  - 심판은 차선 바깥쪽에서 감독하므로, 센서가 심판을 인식하는 문제는 이의신청 사유가 되지 않는다고 명시.
  - 차선 침범: 한쪽 바퀴가 차선 점선을 밟는 경우.
  - 차선 이탈: 한쪽 바퀴가 점선/실선을 완전히 넘어가는 경우.
- 미션수행 경기:
  - 장애물 회피, 신호등, 수직 주차 설명이 그림과 함께 있다.
  - 장애물 회피는 지정 영역과 라인, 우회/진입 조건을 그림으로 설명.
  - 신호등은 색상/표시와 정지/출발 판단이 핵심.
  - 수직 주차는 진입, 정지 위치, 차량 방향, 차선/라인 접촉 관련 감점 상황이 그림으로 설명된다.

### `01_규정_운영/경진대회_사전워크숍.pdf`

- 15페이지.
- 운영계획과 물품 배부 자료.
- 운영계획:
  - 교육/테스트/대회 운영 흐름 설명.
  - 단계별 교육 항목은 개발환경, Arduino, LiDAR, Camera, 조립/통합과 연결된다.
  - 조별 현황 표가 포함되어 있다.
- 물품 배부:
  - 자동차 키트/제어 보드/센서/전원 관련 물품 사진과 연결 방향 설명.
  - 이후 하드웨어 연결 PDF들과 함께 봐야 한다.

## Environment And Training PDFs

### `02_강의자료_환경_센서/성균관대AI자율주행경진대회(SW)_강의자료_개발환경.pdf`

- 62페이지.
- Windows 기준 개발 환경 설치 매뉴얼.
- 순서:
  - PC Windows 버전 확인.
  - LiDAR 드라이버 설치 및 장치 인식 확인.
  - Arduino IDE 2.3.6 설치.
  - Python 3.9.13 설치.
  - PyCharm 2022.1.4 설치.
  - PyCharm interpreter 설정.
  - `opencv-python`, `numpy`, `matplotlib`, `pyserial`, `rplidar-roboticia` 등 라이브러리 설치.
  - 라이브러리 및 장치 인식 실행 확인.
- 설치 링크 원본은 `SKKU_AI_AutoDriving_Competition/설치파일/설치프로그램.txt`에도 있다.

### `02_강의자료_환경_센서/성균관대AI자율주행경진대회(SW)_강의자료_아두이노.pdf`

- 98페이지.
- Arduino 기본과 센서/모터 실습 자료.
- 초반:
  - Arduino Mega 2560, 초음파 센서, 가변저항, 모터드라이버, 전원 연결 소개.
  - Arduino IDE 보드/포트/라이브러리 설정 설명.
- 실습:
  - Exercise 1: 초음파 센서 거리 측정.
  - Exercise 2: 가변저항 입력 읽기 및 LED/출력 확인.
  - Exercise 3: 모터 드라이버와 모터 정/역/정지 제어.
  - Exercise 4: 시리얼 통신으로 Python에서 Arduino 제어.
- 코드 대응:
  - `02_Arduino/Arduino_Exercise/Exercise_1.ino`
  - `Exercise_2.ino`
  - `Exercise_3.ino`
  - `Exercise_4.ino`
  - `02_Arduino/Car_Library.zip`
  - `02_Arduino/Arduino_Exercise/main.py`
- 중요 연결:
  - 모터 드라이버 제어부 COM -> Arduino GND.
  - 모터 드라이버 PWM -> Arduino 5V.
  - 모터 드라이버 IN1 -> Arduino PWM 3번.
  - 모터 드라이버 IN2 -> Arduino PWM 4번.
  - 모터 속도 범위는 0~255.

### `02_강의자료_환경_센서/성균관대AI자율주행경진대회(SW)_강의자료_라이다.pdf`

- 48페이지.
- RPLIDAR 기본 원리와 Python 실습 자료.
- 내용:
  - LiDAR detection/ranging 원리.
  - RPLIDAR A1 스펙과 작동 이미지.
  - `frame_grabber.exe`를 이용한 라이다 스캔 확인.
  - Python LiDAR 기본 함수 사용.
  - 각도 범위와 거리 범위를 기준으로 데이터 필터링.
  - 가장 가까운/먼 거리 판단 실습.
- 코드 대응:
  - `03_LiDAR/frame_grabber.exe`
  - `03_LiDAR/LiDAR_Exercise/Lib_LiDAR.py`
  - `LiDAR_Exercise_2_1.py`, `2_2.py`, `2_3.py`, `2_A1.py`, `3.py`
- 중요 패키지: `rplidar-roboticia`, `numpy`.

### `02_강의자료_환경_센서/성균관대AI자율주행경진대회(SW)_강의자료_카메라.pdf`

- 33페이지.
- Logitech C920 HD PRO Webcam, 이미지 구조, OpenCV 실습 자료.
- 내용:
  - 웹캠 내부 구조와 이미지 형성.
  - RGB/BGR 색상과 이미지 행렬.
  - Exercise 1: RGB color value extracting.
  - Exercise 2: webcam real-time reading.
  - Exercise 3: object detection, traffic light circle.
  - Exercise 4: edge detection, traffic line.
- 코드 대응:
  - `04_OpenCVTest/main.py`
  - `04_OpenCVTest/Function_Library.py`
  - `04_OpenCVTest/Example Image.jpg`
- 중요 함수:
  - `extract_rgb`
  - `initial_setting`
  - `camera_read`
  - `image_show`
  - `object_detection`
  - `edge_detection`

## Hardware, Safety, Debug PDFs

### `03_하드웨어_안전_디버깅/하드웨어 연결 추가 설명.pdf`

- 9페이지.
- 자동차 하드웨어 연결 보조 설명.
- 내용:
  - SMPS, 모터드라이버 연결.
  - 선 색상과 모터드라이버 단자 연결.
  - 아두이노/모터드라이버/SMPS/모터 연결.
  - 잘못 연결하면 안 되는 사례가 사진으로 표시됨.

### `03_하드웨어_안전_디버깅/하드웨어 연결 추가 자료_2.pdf`

- 13페이지.
- 카메라/휠/기구부 추가 조정 자료.
- 내용:
  - 카메라 각도/위치 확인.
  - 휠 축과 기구부 조정.
  - 가변저항 고정.
  - 나사/부품 결합 위치 확인.

### `03_하드웨어_안전_디버깅/배터리 및 SMPS 안전교육.pdf`

- 14페이지.
- 배터리 안전교육과 SMPS 안전교육.
- 내용:
  - 배터리 전압/단자/충전 상태 확인.
  - 전원 연결 순서와 주의사항.
  - SMPS 전압 확인.
  - 모터드라이버와 SMPS 연결 주의.
  - 전원 관련 오결선 방지.

### `03_하드웨어_안전_디버깅/부품 고장 디버깅 방법.pdf`

- 6페이지.
- 하드웨어 고장/오동작 진단 자료.
- 카메라/라이다:
  - 장치관리자 인식 확인.
  - USB 허브 사용 시 허브 전원 연결 후 인식 확인.
  - 포트/드라이버/연결 상태 확인.
- 구동 모터:
  - 전원을 켠 상태에서 Arduino 핀 연결 확인.
  - 접촉 불량 의심 핀을 눌렀을 때 동작하면 해당 핀 재연결.
  - 모터드라이버 초록색 단자 헐거움 확인.
  - 한쪽 모터만 안 돌면 정상 모터 쪽 모터드라이버/SMPS 연결과 교차 연결해 원인 분리.
- 조향 모터:
  - 모터 Arduino 핀 번호 교차 입력으로 점검.

## Code Inventory

### `SKKU_AI_AutoDriving_Competition/설치파일/설치프로그램.txt`

- 설치 링크 목록.
- LiDAR 드라이버: Slamtec CP210x Windows Drivers.
- Arduino IDE: 2.3.6 설치 지시.
- Python: 3.9.13 설치 지시.
- PyCharm: 2022.1.4 설치 지시.

### `01_Environment_Setting/environment_test.py`

- 22줄.
- 환경 확인용 코드.
- import: `RPLidar`, `cv2`, `serial`, `time`.
- Arduino/serial 포트: `COM7`, baudrate `9600`.
- 카메라: `cv2.VideoCapture(cv2.CAP_DSHOW)`.
- LiDAR: `RPLidar('COM6')`.
- 기능: OpenCV 버전 출력, 카메라 open 여부 출력, 라이다 info/health 출력.
- Windows 하드웨어 전제라 Mac에서 그대로 실행하면 포트/DirectShow 문제 가능.

### `01_Environment_Setting/main.py`

- 16줄.
- PyCharm 기본 샘플 코드. `print_hi('PyCharm')`만 수행.

### `02_Arduino/Car_Library.zip`

- 압축 해제하지 않고 목록 확인.
- 내부 파일:
  - `Car_Library.cpp`
  - `Car_Library.h`
- Arduino 실습의 `#include <Car_Library.h>`가 이 라이브러리를 전제로 한다.

### `02_Arduino/Arduino_Exercise/Exercise_1.ino`

- 초음파 센서 실습.
- `Car_Library.h` 사용.
- 핀: `trig = 3`, `echo = 4`.
- `ultrasonic_distance(trig, echo)`로 거리 측정 후 Serial 출력.

### `02_Arduino/Arduino_Exercise/Exercise_2.ino`

- 가변저항 실습.
- 핀: `analogPin = A5`.
- 가변저항 값을 읽어 Serial 출력하고 LED에 analog write.

### `02_Arduino/Arduino_Exercise/Exercise_3.ino`

- 모터 실습.
- 핀: `motorA1 = 3`, `motorA2 = 4`.
- `motor_forward`, `motor_backward`, `motor_hold`로 정방향/역방향/정지 테스트.
- 예제 속도: forward 75, backward 150.

### `02_Arduino/Arduino_Exercise/Exercise_4.ino`

- Serial 수신값 기반 Arduino 실습.
- 수신된 값을 읽어 동작을 분기하는 구조.

### `02_Arduino/Arduino_Exercise/Function_Library.py`

- 396줄.
- `04_OpenCVTest/Function_Library.py`와 같은 구조의 Python 라이브러리.
- 클래스:
  - `libARDUINO`: serial 초기화.
  - `libLIDAR`: RPLIDAR 초기화, 상태, scan, RPM, 각도/거리 필터.
  - `libCAMERA`: OpenCV 카메라, 색상 변환, RGB 추출, 객체 검출, 엣지 검출.
- import:
  - `cv2`
  - `serial`
  - `numpy`
  - `matplotlib.pyplot`
  - `rplidar.RPLidar`

### `02_Arduino/Arduino_Exercise/main.py`

- Python에서 Arduino serial 제어를 시도하는 예제.
- `arduino_port = 'COM7'`.
- `Function_Library`의 Arduino 클래스 사용.

### `03_LiDAR/frame_grabber.exe`

- Windows PE32 GUI 실행 파일.
- LiDAR 스캔 확인용으로 강의자료에 등장한다.
- Mac에서 실행하지 않았다.

### `03_LiDAR/LiDAR_Exercise/Lib_LiDAR.py`

- 64줄.
- `RPLidar`와 `numpy` 사용.
- 클래스 `libLidar`.
- 함수:
  - `init`
  - `scanning`
  - `stop`
  - `setRPM`
  - `getRPM`
  - `getAngleRange`
  - `getDistanceRange`
  - `getAngleDistanceRange`
  - `get_far_distance`
  - `get_near_distance`

### `03_LiDAR/LiDAR_Exercise/LiDAR_Exercise_2_1.py`

- `Lib_LiDAR`를 import.
- `COM8` 포트 사용.
- LiDAR 기본 데이터 확인 실습.

### `03_LiDAR/LiDAR_Exercise/LiDAR_Exercise_2_2.py`

- `COM4` 포트 사용.
- 라이다 각도/거리 범위 필터링 실습으로 보인다.

### `03_LiDAR/LiDAR_Exercise/LiDAR_Exercise_2_3.py`

- `COM4` 포트 사용.
- 라이다 거리/각도 조건 판단 실습으로 보인다.

### `03_LiDAR/LiDAR_Exercise/LiDAR_Exercise_2_A1.py`

- `COM4` 포트 사용.
- LiDAR Exercise 2 계열의 A1 장치용 실습 코드.

### `03_LiDAR/LiDAR_Exercise/LiDAR_Exercise_3.py`

- `COM4` 포트 사용.
- 라이다 확장 실습.

### `04_OpenCVTest/Example Image.jpg`

- JPEG, 676x523.
- OpenCV 이미지 처리 예제 입력.

### `04_OpenCVTest/Function_Library.py`

- 396줄.
- 카메라/OpenCV 실습의 핵심 라이브러리.
- 주요 상수:
  - `WAIT_TIME = 2`
  - `SCAN_TYPE = "normal"`
  - `SAMPLE_RATE = 10`
  - `MAX_BUFFER_SIZE = 3000`
  - `VARIANCE = 30`
  - `SATURATION = 150`
  - `FORWARD_THRESHOLD = 0.3`
  - `COLOR = ("RED", "GREEN", "BLUE", "YELLOW")`
  - `DIRECTION = ("FORWARD", "LEFT", "RIGHT")`
  - `HUE_THRESHOLD = ([4, 176], [40, 80], [110, 130], [20, 40])`
- 주요 클래스:
  - `libARDUINO`: serial 초기화.
  - `libLIDAR`: RPLIDAR 초기화/스캔/필터링.
  - `libCAMERA`: 카메라, 색상 변환, 검출.
- `libCAMERA` 주요 함수:
  - `file_read`
  - `rgb_conversion`
  - `hsv_conversion`
  - `gray_conversion`
  - `color_extract`
  - `extract_rgb`
  - `initial_setting`
  - `camera_read`
  - `image_show`
  - `color_filtering`
  - `gaussian_blurring`
  - `canny_edge`
  - `histogram_equalization`
  - `hough_transform`
  - `morphology`
  - `object_detection`
  - `edge_detection`
- `initial_setting`은 `cv2.CAP_DSHOW`를 사용하므로 Windows DirectShow 전제.

### `04_OpenCVTest/main.py`

- 41줄.
- `Function_Library as fl` import.
- `EPOCH = 500000`.
- `libCAMERA` 환경 생성.
- 실습 블록:
  - Exercise 1: RGB color value extracting. 주석 처리된 예제는 `Example Image.jpg`를 읽고 `extract_rgb`를 호출.
  - Exercise 2: webcam real-time reading. 현재 `env.image_show(frame0, frame1)` 활성화.
  - Exercise 3: traffic light circle object detection. TODO 주석 블록.
  - Exercise 4: traffic line edge detection. TODO 주석 블록.
- 두 카메라를 전제로 `env.initial_setting(capnum=2)` 호출.

### `04_OpenCVTest/Readme.txt`

- `Function_Library.py` 설명.
- 파일을 PyCharm 프로젝트 경로에 넣으라는 안내.
- 함수 설명:
  - `object_detection`: 색 필터링, grayscale, Hough circle, HSV 변환, 주변 픽셀 탐색, `cv2.circle`.
  - `edge_detection`: grayscale, histogram equalization, Canny edge, ROI, Hough transform, `cv2.line`.

### System/Metadata Files

- `.DS_Store` 3개: macOS Finder 메타 파일. 내용 분석 대상 아님.
- `04_OpenCVTest/Thumbs.db`: Windows 썸네일 캐시 파일. 실행/분석 대상 아님.

## File Roles

- 공식/권위 자료:
  - `01_규정_운영/제4회 성균관대학교 AI자율주행경진대회(SW부문) 규정집_ver2.0.pdf`
- 설명/보조 공식 자료:
  - `01_규정_운영/제4회_성균관대학교_AI자율주행경진대회_SW부문_룰미팅_ver2.1.pdf`
  - `01_규정_운영/경진대회_사전워크숍.pdf`
- 교육 자료:
  - `02_강의자료_환경_센서/성균관대AI자율주행경진대회(SW)_강의자료_개발환경.pdf`
  - `02_강의자료_환경_센서/성균관대AI자율주행경진대회(SW)_강의자료_아두이노.pdf`
  - `02_강의자료_환경_센서/성균관대AI자율주행경진대회(SW)_강의자료_라이다.pdf`
  - `02_강의자료_환경_센서/성균관대AI자율주행경진대회(SW)_강의자료_카메라.pdf`
- 현장 하드웨어 자료:
  - `03_하드웨어_안전_디버깅/하드웨어 연결 추가 설명.pdf`
  - `03_하드웨어_안전_디버깅/하드웨어 연결 추가 자료_2.pdf`
  - `03_하드웨어_안전_디버깅/배터리 및 SMPS 안전교육.pdf`
  - `03_하드웨어_안전_디버깅/부품 고장 디버깅 방법.pdf`
- 교육 코드:
  - `SKKU_AI_AutoDriving_Competition/교육코드/**`.
- 원본/보존 대상:
  - 모든 PDF, 교육 코드, `Car_Library.zip`, `frame_grabber.exe`, `Example Image.jpg`.
- Codex 생성물:
  - `.codex_init/**`
  - `SKKU_AI_AutoDriving_Competition/.venv`
  - `agent.md`
  - `CODEX_CONTEXT.md`

## Confirmed Facts vs Inference

확인된 사실:

- 모든 PDF는 `pdfinfo`, `pdftotext`, `pdftoppm`로 확인했다.
- 모든 PDF 페이지는 PNG로 렌더링했고 문서별 contact sheet를 육안 확인했다.
- `Car_Library.zip` 내부에는 `Car_Library.cpp`, `Car_Library.h`가 있다.
- `frame_grabber.exe`는 Windows PE32 GUI 실행 파일이다.
- `Example Image.jpg`는 676x523 JPEG다.
- `.venv`에서 `cv2`, `numpy`, `serial`, `matplotlib`, `rplidar.RPLidar` import가 성공했다.
- 설치 안내 문서와 개발환경 PDF는 Windows + Python 3.9.13 + Arduino IDE 2.3.6 + PyCharm 2022.1.4를 지정한다.

추론 또는 구조 기반 판단:

- `Function_Library.py`가 Arduino와 OpenCVTest에 중복되어 있는 것은 교육 편의를 위해 실습 폴더별로 복사된 것으로 보인다.
- Mac `.venv`는 실제 하드웨어 실행 환경이라기보다 분석/보조 실행 환경이다. 자료와 코드가 Windows COM 포트와 DirectShow를 전제로 하기 때문이다.
- `.DS_Store`와 `Thumbs.db`는 OS 캐시/메타 파일로 원본 학습 자료나 제출물은 아니다.

## Partially Inspected Areas

- `frame_grabber.exe`는 실행하지 않았다. 파일 타입과 역할만 확인했다.
- `.DS_Store`, `Thumbs.db`는 메타/캐시 파일로 내용 분석하지 않았다.
- 하드웨어 연결, 카메라, 라이다, Arduino 실제 장치 실행은 하지 않았다. 현재 작업은 파일/문서/코드 확인과 로컬 Python 패키지 import 검증까지다.
- `Car_Library.zip`은 압축을 풀지 않고 내부 목록만 확인했다. 원본 보존을 위해 별도 추출하지 않았다.
