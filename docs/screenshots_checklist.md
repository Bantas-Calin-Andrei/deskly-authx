# Checklist capturi de ecran (cerință eliminatorie din barem)

> Toate capturile trebuie să includă vizibil:
> - prompt complet `calinbantas@deskly-vm:~/deskly-authx$`
> - data și ora sistemului (clock-ul Ubuntu sus dreapta sau `date` rulat)
> - titlul ferestrei VirtualBox („deskly-vm-calin")
> - request/response complet pentru atacuri (nu doar fragmente)

## A. Setup mediu (5 capturi minim)

- [ ] **01_vm_about**: `Settings → About` din Ubuntu (versiune 22.04)
- [ ] **02_uname**: `uname -a && hostname && whoami && date`
- [ ] **03_python**: `python3 --version && psql --version`
- [ ] **04_postgres_db**: `sudo -u postgres psql -c "\l"` (DB `authx_db` listată)
- [ ] **05_pip_install**: ultimele linii din `pip install -r requirements.txt`

## B. Rularea aplicației (3 capturi)

- [ ] **06_migrate**: `python manage.py migrate` cu toate migrațiile aplicate
- [ ] **07_seed**: `python manage.py shell < scripts/seed_users.py`
- [ ] **08_runserver**: `python manage.py runserver 0.0.0.0:8000` cu mesajul „Starting development server"

## C. Aplicație în browser (4 capturi)

- [ ] **09_register_page**: `/accounts/register/` cu banner-ul roșu „MODE: VULNERABLE"
- [ ] **10_login_page**: `/accounts/login/` cu același banner
- [ ] **11_after_login**: lista de tickets după login reușit
- [ ] **12_create_ticket**: ticket creat cu succes

## D. PoC vulnerabilități v1 (12 capturi - **cele mai importante!**)

### 4.1 - Weak password policy
- [ ] **13_v1_weak_attack**: ieșirea `python3 attacks/01_weak_password.py`
- [ ] **14_v1_weak_browser**: capturi browser cu cont creat cu parola `1`

### 4.2 - Stocare nesigură
- [ ] **15_v1_md5_dump**: ieșirea `bash attacks/02_inspect_password_storage.sh`
  (vezi clar prefixul `unsalted_md5$`)
- [ ] **16_v1_md5_crack**: `echo -n password | md5sum` egal cu hash-ul lui victim

### 4.3 - Brute force
- [ ] **17_v1_brute**: ieșirea `python3 attacks/03_brute_force.py victim`
  cu mesaj `[+] HIT! ... password='password'`

### 4.4 - User enumeration
- [ ] **18_v1_enum**: ieșirea `python3 attacks/04_user_enumeration.py`
  cu coloana de mesaje arătând „NO-SUCH-USER" vs „EXISTS"

### 4.5 - Cookie nesigur
- [ ] **19_v1_cookies**: ieșirea `bash attacks/05_session_inspection.sh`
  cu antetul `Set-Cookie: sessionid=...` **fără** HttpOnly/Secure/SameSite

### 4.6 - Reset token predictibil
- [ ] **20_v1_reset_request**: GET `/accounts/forgot-password/` + POST cu username `victim`,
  capturând token-ul afișat
- [ ] **21_v1_reset_attack**: ieșirea `python3 attacks/06_password_reset.py 4`
  cu mesaj `[+] PASSWORD RESET SUCCESS`
- [ ] **22_v1_reset_login**: login cu noua parolă `PWNED_BY_ATTACKER_42!`

## E. Re-test după fix (v2) (6 capturi)

Repornește aplicația cu `SECURITY_MODE=fixed` și apoi:

- [ ] **23_v2_banner**: pagina login cu banner-ul VERDE „MODE: FIXED"
- [ ] **24_v2_weak**: rulează `01_weak_password.py` → toate parolele REJECTED
- [ ] **25_v2_md5_gone**: rulează `02_inspect_password_storage.sh` → vezi `argon2$argon2id$...`
- [ ] **26_v2_brute**: rulează `03_brute_force.py victim` → după 5 încercări apare `[!] LOCKED OUT`
- [ ] **27_v2_enum**: rulează `04_user_enumeration.py` → toate verdictele „(uniform)" și timp aproape egal
- [ ] **28_v2_cookies**: rulează `05_session_inspection.sh` → vezi `HttpOnly; SameSite=Lax`
- [ ] **29_v2_reset**: rulează `06_password_reset.py 4` → mesaj „token rejected"

## F. Audit & logging (2 capturi)

- [ ] **30_audit_file**: `tail -n 30 audit.log` cu evenimentele LOGIN_FAILED, LOGIN_SUCCESS, etc.
- [ ] **31_audit_db**: `psql ... -c "SELECT * FROM accounts_auditlog ORDER BY id DESC LIMIT 15;"`

## G. Cod și branch-uri Git (2 capturi)

- [ ] **32_git_branches**: `git branch` arătând `vulnerable` și `fixed`
- [ ] **33_git_log**: `git log --oneline --all --graph` cu commit-urile semnate

---

**TOTAL minim: 33 capturi** — baremul cere "capturi pas cu pas pentru fiecare etapă".

> Tip: pentru screenshot-uri în Ubuntu folosește `Print Screen` sau aplicația
> "Screenshot" preinstalată. Salvează-le într-un folder dedicat:
> `~/Desktop/proiect_capturi/` și redenumește-le exact ca în lista de mai sus
> ca să le poți insera ușor în raport.
