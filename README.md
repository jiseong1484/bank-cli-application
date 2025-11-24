

# 🏦 Bank CLI Application  
### MySQL 기반 금융 시스템 CLI Program  
**Python · MySQL · Layered Architecture · Secure Auth · Card & Payment System**

---

## 📌 프로젝트 개요  
이 프로젝트는 **MySQL 기반의 은행 시스템을 Python CLI 형태로 구현한 프로그램**입니다.  

실제 은행 서비스의 핵심 기능(계좌, 카드, 입출금, 송금, 신용카드 결제, 관리자 기능 등)을  
CLI 환경에서 안전하게 동작하도록 모델링한 **Full-Stack DB Application**입니다.

---

## 🚀 주요 기능 (Highlights)

### 👤 회원 / 인증 시스템
- 회원가입 / 로그인  
- Salt + Hash 기반 비밀번호 저장  
- 사용자 상태 관리 (ACTIVE / INACTIVE / SUSPENDED)  
- 최근 로그인 시간 업데이트  

### 💰 계좌 시스템
- 계좌 개설 (랜덤 10자리 계좌번호 생성)  
- 계좌 PIN 설정 (별도 AccountAuth 테이블에서 해시 저장)  
- 입금, 출금, 송금  
- 거래 내역 조회(Transaction 테이블)  
- **계좌 삭제(DELETE 구현 + ON DELETE CASCADE)**  

### 💳 카드 시스템
- 체크카드 & 신용카드 발급  
- 체크카드 → 즉시 출금  
- 신용카드 → CAPTURE 후 청구서에서 일괄 결제  
- 카드별 거래 내역 관리  

### 🧾 신용카드 청구서
- 미청구(CAPTURED) 내역 조회  
- 총액 계산  
- 계좌 PIN 검증 후 출금  
- CreditCardPayment 생성  
- 연결된 CreditCardTransaction 묶음 처리  

### 🔑 관리자(Admin) 시스템
- 회원 목록 조회  
- 회원 상태 변경  
- 회원 담당 관리자 설정  
- 회원 계좌/카드 관리  
- **super admin만 다른 admin 생성 가능**  

---

## 🧱 아키텍처 구조

```text
UI (main.py)
   ↓
Service Layer (비즈니스 로직)
   ↓
Repository Layer (SQL 실행)
   ↓
MySQL Database
```

### 📁 디렉토리 구조

```text
bank_project/
│── main.py
│── db.py
│── db_config.py
│── schema.sql
│
├── utils/
│     ├── auth_utils.py
│     ├── validator.py
│     └── account_select.py
│
├── repo/
│     ├── repositories_person.py
│     ├── repositories_auth.py
│     ├── repositories_account.py
│     ├── repositories_card.py
│     ├── repositories_credit.py
│     ├── repositories_transaction.py
│     ├── repositories_user.py
│     └── repositories_admin.py
│
└── services/
      ├── auth_service.py
      ├── account_service.py
      ├── transaction_service.py
      ├── card_service.py
      ├── profile_service.py
      └── admin_service.py
      
```

---

## 🗄️ 데이터베이스 설계 (요약)

### 주요 테이블
- **Person** — 회원 기본 정보  
- **UserAuth** — 비밀번호 salt/hash  
- **User** — 사용자 상태 관리  
- **Admin** — 관리자 정보  
- **Account / AccountAuth** — 계좌 및 PIN  
- **Card** — 체크/신용카드  
- **Transaction** — 입출금/송금/카드 결제 내역  
- **CreditCardTransaction** — 신용카드 개별 결제  
- **CreditCardPayment** — 청구서

**DELETE 정책:**  
- 계좌 삭제만 물리적 DELETE 사용  
- Card, Transaction 등은 **ON DELETE CASCADE**  

---

## 🛠 기술 스택

| 분류 | 기술 |
|------|------|
| Language | Python |
| DB | MySQL |
| Connector | PyMySQL |
| Architecture | Layered Architecture |
| Auth | SHA-256 + Salt 기반 해시 |
| Environment | macOS, Python venv |
| Tools | Git, VSCode |

---

## 📦 설치 및 실행 방법

### 1. 가상환경 생성 & 패키지 설치

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. 실행

```bash
python main.py
```

---

## 🔐 초기 Super Admin 생성 예시

```sql
-- 예시: admin@example.com 계정을 Super Admin으로 승격
USE bank;

SELECT person_id, name, email
FROM Person
WHERE email = 'admin@example.com';

INSERT INTO Admin (person_id, admin_level, status)
VALUES (1, 2, 'ACTIVE');
```

---

## 💡 프로젝트 특징 정리

- MySQL 기반으로 직접 설계한 **완전한 데이터베이스 모델**   
- 역할 기반 접근 제어(RBAC) 반영  
- 계좌/카드/신용카드 결제 흐름이 실제 은행 로직과 유사  
- 안전한 인증 구조(비밀번호 및 PIN 모두 해시 저장)  
- DELETE + CASCADE 활용하여 DB 무결성 강화  
- 전부 CLI 기반으로 직관적인 메뉴 흐름 구현  

---
