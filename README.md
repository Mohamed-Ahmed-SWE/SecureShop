# SecureShop

An online store built with Django and hardened against common attacks. It comes with a second, deliberately weak store, so each attack can be shown working on one and blocked on the other.

University team project for **CET431 Software Security, Fall 2026**.

![The shop page](docs/screenshots/shop.png)

## Demo video

<!-- PUT THE VIDEO LINK HERE -->

[Watch the demo](docs/demo.mp4) (55 seconds, computer voice and captions). It shows the store, two attacks on the weak store, and the scanner.

## Team

- Mohamed Ahmed
- Abdelrahman Mahdy
- Ehab Reda
- Fady Mahrous
- Ahmed Hossam
- Eslam

This is a tidied copy. The original repository is [abdelrhmanmahdY/software-sec-e-commerce-](https://github.com/abdelrhmanmahdY/software-sec-e-commerce-).

## Red Team and Blue Team

The course project had two sides:

| Side | What it did |
|---|---|
| **Blue Team** (defense) | Built the secure store and protected it: roles, login lockout, two-factor login, HTTPS and the audit log |
| **Red Team** (attack) | Built the weak store, attacked both stores on a local computer, and wrote the attack scripts, the scanner and the penetration test report |

The Red Team reported each problem with its proof, and the fix was then tested again.

## What is inside

| Folder | Contents |
|---|---|
| `users`, `products`, `carts`, `orders`, `dashboard`, `audit`, `config` | The secure store |
| `naive_shop` | The weak store. **Its holes are on purpose. Never put it online.** |
| `red_team/scanner` | A web page that checks the secure store and reports the results |
| `red_team/live_tests` | The attack and security test scripts |
| `red_team/labs` | Small examples of each course lab, weak and safe versions |
| `docs/reports` | The final reports (PDF) |
| `docs/screenshots`, `docs/demo.mp4` | Pictures and the demo video |
| `nginx`, `scripts`, `certs` | HTTPS settings and certificates |

## Run the secure store

You need Docker.

```bash
git clone https://github.com/Mohamed-Ahmed-SWE/SecureShop.git
cd SecureShop
docker compose up -d --build --wait
```

Open **https://localhost**. The browser warns about the certificate because it is made on your own computer. The database, the demo data and the certificate are created on the first start. If you see "502 Bad Gateway", wait a few seconds and reload.

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `Admin!2026#Secure` |
| Staff | `staff` | `Staff!2026#Secure` |
| Customer | `customer` | `Customer!2026#Secure` |

These accounts are for the local demo only.

| Page | Address |
|---|---|
| Store | `https://localhost/` |
| Audit log (staff) | `https://localhost/dashboard/audit/` |
| API documentation (admin) | `https://localhost/api/docs/` |
| Test email inbox | `http://localhost:8025/` |

To stop it: `docker compose down`. To restore the demo data: `docker compose exec web python manage.py seed_data --clear`. With `make`, the same steps are `make up`, `make down` and `make reset`.

## How it is protected

```
Browser  --HTTPS-->  Nginx  -->  Django (Gunicorn)  -->  PostgreSQL
```

- **HTTPS:** TLS 1.2 and 1.3 only, and HTTP is redirected to HTTPS
- **Login:** lockout after 5 wrong passwords, optional two-factor login with recovery codes, email confirmation, and 30-minute sessions
- **Permissions:** customer, staff and admin roles. Customers can open only their own orders
- **Checkout:** prices come from the server, and stock, coupon and store credit are checked in one database transaction
- **Audit log:** records logins, lockouts, refused requests and data changes, without passwords

| Cart | Admin dashboard |
|---|---|
| ![The cart](docs/screenshots/cart.png) | ![The admin dashboard](docs/screenshots/dashboard.png) |

![The audit log](docs/screenshots/audit-log.png)

## The weak store against the secure store

| # | Attack | Weak store | Secure store |
|---|---|---|---|
| V1 | Change the price in the request | Works | Blocked |
| V2 | Use the same coupon twice | Works | Blocked |
| V3 | Read another customer's order | Works | Blocked |
| V4 | Get an order without paying | Works | Blocked |
| V5 | Pretend to be another user with a cookie | Works | Blocked |
| V6 | Guess passwords without a limit | Works | Blocked |
| V7 | Open the admin page without login | Works | Blocked |

Run all seven attacks on the weak store. It needs only Python and runs on your computer only:

```bash
python red_team/live_tests/run_naive_suite.py
```

To open it in the browser, run `python naive_shop/app.py` and go to `http://127.0.0.1:8010`.

![The admin page of the weak store, open without login](docs/screenshots/weak-store.png)

## Test the secure store

```bash
# Unit tests
docker compose exec -e SECURE_SSL_REDIRECT=False web python manage.py test

# Scanner page, then open http://127.0.0.1:8787
python red_team/scanner/server.py
```

The scanner accepts only a store on your own computer. It places orders and creates test accounts, so restore the demo data after it. Its results are saved in `red_team/evidence/`, which is not uploaded.

![Scanner results](docs/screenshots/scanner.png)

A scan in December 2026 found six problems, including orders without payment and broken cart buttons. They are fixed in this copy. On 26 December 2026 all 11 scanner checks and all 40 unit tests passed.

## Reports

- [Security design](docs/reports/security-design-report.pdf)
- [Penetration test](docs/reports/penetration-test-report.pdf)
- [Design and test results](docs/reports/design-and-test-results.pdf)

The reports describe the project as it was in November 2026, before the December scan and fixes.

## Putting it online

Copy `.env.example` to `.env`, then set your own `SECRET_KEY`, database password, `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`, and set `SEED_DATA=False` so the demo accounts are not created. Put a real certificate in `certs/fullchain.pem` and `certs/privkey.pem`. This project was made for a course and has not been reviewed for real customers.
