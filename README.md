# SecureShop

A software security project. The Red Team attacked an online store, the Blue Team closed the holes, and an automated scanner checks that they stay closed. It comes with a second, deliberately weak store, so each attack can be shown working on one and blocked on the other.

University team project for **CET431 Software Security, Fall 2026**.

![The shop page](docs/screenshots/shop.png)

## Demo video



https://github.com/user-attachments/assets/05349ad3-215e-4e1c-8eef-e0233fc04b43



[Watch the demo](docs/demo.mp4) (55 seconds, computer voice and captions). It shows the store, two attacks on the weak store, and the scanner.

## Team

| Side | Members | What the side did |
|---|---|---|
| **Red Team** (attack) | Mohamed Ahmed, Ehab Reda, Ahmed Hossam | Looked for holes, attacked the weak store and the secure store on a local computer, and reported each hole with its proof |
| **Blue Team** (defense) | Fady Mahrous, Abdelrahman Mahdy, Eslam | Built and protected the secure store, and closed the holes |

This is a tidied copy. The original repository is [abdelrhmanmahdY/software-sec-e-commerce-](https://github.com/abdelrhmanmahdY/software-sec-e-commerce-).

## How the project worked

1. **Attack:** the attacks were tried on the weak store first, to show what happens without protection.
2. **Report:** each hole in the secure store was written down with its cause and its danger.
3. **Fix:** the hole was closed in the code.
4. **Test again:** the same attack was repeated to make sure that it is blocked.
5. **Automate:** the team made a scanner that runs 11 checks with one click.

## Holes found and closed

| Hole in the first version | Danger | How it was closed |
|---|---|---|
| Checkout without enough credit or stock | Critical | Credit and stock are checked in one locked database transaction |
| Reading other customers' orders | High | Customers get only their own orders, and admin pages need a role |
| Sending your own price or order status | High | The price comes from the database, and only staff can change the status |
| Using a coupon more than once | High | Each use is saved, and the database refuses a second one |
| Guessing passwords without a limit | High | Login locks for 15 minutes after 5 wrong passwords |
| Newsletter coupons that are easy to guess | Medium | Coupon codes are random |
| A login token that still works after logout | Medium | The refresh token is cancelled at logout |
| API documentation open to everyone | Medium | Only an admin can open it |
| Error messages that show internal details | Low | The messages are general |

These come from the November 2026 penetration test. The store was also tested for SQL injection, XSS and CSRF, and none was found.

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

The scanner found six more problems in December 2026. They are fixed in this copy:

- Orders could be created without paying
- The second checkout did not charge shipping
- Hidden products could still be bought
- The cart could be changed with a plain link (GET)
- Signing up through the API sent no confirmation email
- The cart quantity buttons did not work

On 26 December 2026 all 11 scanner checks and all 40 unit tests passed. The unit tests also run on GitHub after each change.

## Reports

- [Security design](docs/reports/security-design-report.pdf)
- [Penetration test](docs/reports/penetration-test-report.pdf)
- [Design and test results](docs/reports/design-and-test-results.pdf)

The reports describe the project as it was in November 2026, before the December scan and fixes.

## Putting it online

Copy `.env.example` to `.env`, then set your own `SECRET_KEY`, database password, `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`, and set `SEED_DATA=False` so the demo accounts are not created. Put a real certificate in `certs/fullchain.pem` and `certs/privkey.pem`. This project was made for a course and has not been reviewed for real customers.

## License

[MIT](LICENSE). Anyone can use this code. All team members agreed.
