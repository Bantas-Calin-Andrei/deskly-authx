# Script clip video — 5–10 minute

> Cerințe barem (30 puncte):
> - claritate explicație (10p)
> - demonstrație live autentică (10p)
> - înțelegere tehnică (10p)
> - studentul trebuie să fie identificabil vocal

Folosește **OBS Studio** (gratuit, instalează cu `sudo snap install obs-studio`)
sau **SimpleScreenRecorder** pentru a înregistra ecranul.

---

## Minutul 0:00 – 0:30 — Intro (cameră opțional, voce obligatoriu)

> "Bună ziua, mă numesc **Bantas Calin Andrei**, sunt student la
> Facultatea de Matematică și Informatică, Universitatea din București,
> și prezint în continuare proiectul numărul 2 — **Break the Login** —
> pentru cursul de Dezvoltarea Aplicațiilor Software Securizate, predat
> de domnul Conf. Dr. Marius Iulian Mihăilescu.
>
> Aplicația se numește **AuthX**, e construită în Django cu PostgreSQL,
> și rulează pe o mașină virtuală Ubuntu 22.04 cu hostname `deskly-vm`."

→ Arată terminalul cu `whoami && hostname && date`.

## Minutul 0:30 – 1:30 — Prezentarea aplicației

> "Aplicația are două versiuni controlate prin variabila de mediu
> `SECURITY_MODE` — `vulnerable` și `fixed`. Pe scurt, e un sistem de
> autentificare cu register, login, logout, forgot-password și un
> modul minimal de tickets care folosește sesiunea pentru autorizare."

→ Arată browserul pe `/accounts/login/` cu banner-ul roșu, apoi pagina de tickets după login.

## Minutul 1:30 – 4:30 — Demonstrarea atacurilor (v1)

Pentru fiecare din cele 6, rulează scriptul în terminal și arată
rezultatul. **Vorbește scurt înainte de fiecare atac:**

### 4.1 (15 sec)
> "Primul atac: politică slabă de parole. Înregistrez un cont cu parola
> `1`. Aplicația o acceptă fără să se plângă."
→ rulează `python3 attacks/01_weak_password.py`

### 4.2 (30 sec)
> "Al doilea: stocarea parolelor. Aplicația folosește MD5 nesalt-uit,
> care e rupt de aproape 30 de ani. Dump-uiesc tabelul cu parole..."
→ rulează `bash attacks/02_inspect_password_storage.sh`
→ apoi: `echo -n password | md5sum` și compară cu hash-ul lui `victim`

### 4.3 (30 sec)
> "Al treilea: brute force. Nu există nicio limită pe câte parole pot
> încerca. Folosesc un dicționar de 31 de parole comune."
→ rulează `python3 attacks/03_brute_force.py victim`
→ atrage atenția pe `[+] HIT! password='password'`

### 4.4 (30 sec)
> "Al patrulea: user enumeration. Mesajele de eroare diferă: pentru un
> user inexistent primesc «User does not exist», pentru un user real cu
> parolă greșită primesc «Wrong password». Asta îmi spune ce conturi
> există fără să am nevoie de credențiale valide."
→ rulează `python3 attacks/04_user_enumeration.py`

### 4.5 (30 sec)
> "Al cincilea: cookie-urile de sesiune nu au `HttpOnly`, `Secure` sau
> `SameSite`. Asta înseamnă că orice XSS poate fura sesiunea, iar
> CSRF e mult mai ușor."
→ rulează `bash attacks/05_session_inspection.sh`
→ arată antetul `Set-Cookie` din output

### 4.6 (45 sec)
> "Ultimul: token de reset predictibil. Algoritmul e
> `(user_id × 1234) mod 10000` — adică doar 10000 valori posibile, și e
> deterministic. Dacă știu user_id-ul țintei (care e enumerabil prin
> atacul anterior), pot calcula token-ul direct, fără să accesez emailul
> victimei."
→ deschide UI: forgot-password pentru `victim`, vezi token-ul afișat
→ rulează `python3 attacks/06_password_reset.py 4`
→ login cu noua parolă

## Minutul 4:30 – 5:00 — Tranziția la fix

> "Acum opresc aplicația și o repornesc cu `SECURITY_MODE=fixed`."

→ Ctrl+C, apoi `export SECURITY_MODE=fixed && python manage.py runserver 0.0.0.0:8000`
→ refresh browser → banner verde „MODE: FIXED"

## Minutul 5:00 – 8:00 — Re-testarea atacurilor (v2)

Rulează **aceleași scripturi** una după alta:

### 4.1 → toate parolele REJECTED  
### 4.2 → hash-urile încep cu `argon2$argon2id$v=19...`  
### 4.3 → după 5 încercări `[!] LOCKED OUT`  
### 4.4 → toate verdictele uniform → „Invalid credentials"  
### 4.5 → cookie are `HttpOnly` și `SameSite=Lax`  
### 4.6 → mesaj „token rejected"

> "Toate cele 6 atacuri au fost neutralizate. Fix-urile concrete sunt:
> Argon2 pentru hashing, validatori de parolă cu minim 12 caractere,
> django-axes cu lockout după 5 încercări, mesaj uniform «Invalid
> credentials» cu timp constant, flag-uri `HttpOnly`/`SameSite` și
> token de reset de 256 de biți random cu expirare 15 minute și
> single-use."

## Minutul 8:00 – 9:00 — Audit & logging

→ `tail -n 30 audit.log` — arată evenimentele înregistrate

> "Toate acțiunile sensibile — register, login reușit/eșuat, logout,
> reset parolă — sunt înregistrate atât în PostgreSQL în tabelul
> `accounts_auditlog`, cât și într-un fișier de log."

→ `psql -h localhost -U authx_user -d authx_db -c "SELECT timestamp, action, ip_address FROM accounts_auditlog ORDER BY id DESC LIMIT 10;"`

## Minutul 9:00 – 9:30 — Concluzie

> "În concluzie, am demonstrat în mediu controlat 6 vulnerabilități
> reale dintr-un sistem de autentificare, am implementat fix-urile
> corespunzătoare folosind primitive standard din ecosistemul Django,
> și am verificat prin re-testare că atacurile nu mai funcționează.
>
> Vă mulțumesc."

---

## Tips practice

- **Mărește font-ul terminalului** la 14-16pt înainte să înregistrezi
- **Activează în OBS** afișarea cursor highlight (e la Settings → Cursor)
- **Vorbește rar și clar** — mai bine 9 minute clar decât 5 minute repede
- Dacă te încurci, poți tăia bucăți și concatena (kdenlive, gratuit)
