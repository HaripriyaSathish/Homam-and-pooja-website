# Homam & Pooja Services – Website

Django 5.2 + MySQL website with an admin panel, Cashfree payments and booking e-mails.

## Run the website

Open a terminal in this folder and run:

```
venv\Scripts\activate
python manage.py runserver
```

* Website: http://127.0.0.1:8000/
* Admin panel: http://127.0.0.1:8000/admin  (username **admin**, password **admin123**)

If port 8000 is already used by another program on this computer, start on another port:

```
python manage.py runserver 8010
```

## Where to edit things (Admin panel)

| What | Admin menu |
|---|---|
| Logo, phone numbers, WhatsApp, e-mail, address, footer, copyright | 1. Website Content → Website Settings |
| Page banners, menu names | 1. Website Content → Website Pages |
| Every other text on a page – button labels, notes, lists, FAQs, form messages | Website Pages → open the page → “Words & labels on this page” (texts used on every service / country / city page, the header and footer, and the booking e-mails have their own entries in the same list). The left column shows the original wording. |
| Every section on every page (text, images, cards, buttons) | Website Pages → open a page → “Edit text & images →”, or Page Sections → Add (choose the page and the design) |
| Home slider | Home Slider |
| Reviews, videos, gallery photos | Reviews / Videos / Gallery Photos |
| Mantras (English, Tamil, Hindi verses) | Mantras – type the verses in English and save; Tamil and Hindi are created automatically and can be corrected by hand |
| Events | Events |
| Locations (countries & cities) | Countries |
| Services, prices, packages, categories | 2. Services & Prices |
| Bookings and payments | 3. Bookings & Payments |
| Contact form messages | Contact Enquiries |

All uploaded images and videos are stored in the `media` folder.

**Words & labels for developers:** templates write texts as `{% txt "page" "Original wording" %}` (see `core/wording.py`).
After adding or changing texts in the code, run `python manage.py sync_wording --prune --export` and commit
`core/wording_defaults.json`; every `migrate` then adds the new texts to the database. Texts edited in the admin are never overwritten.

## Settings (.env file)

All passwords and keys are in the `.env` file (never share it).

**Going live with Cashfree** – replace the two TEST keys with your live (production) keys from the Cashfree dashboard and restart the server. The site switches from the sandbox to production by itself:

```
CASHFREE_APP_ID=xxxxxxxxxxxxxxxx
CASHFREE_SECRET_KEY=cfsk_ma_prod_xxxxxxxx
```

**Booking e-mails (SMTP)** – set these in the admin panel: *Website Settings → Email (SMTP) Settings* (server, port, encryption, login, password, “From” address), save, then click **Send test email**. For Gmail use an *App Password* (Google Account → Security → App passwords).

While the SMTP server or login is empty, e-mails are printed in the runserver terminal instead of being sent.

## Reset demo content

To reload all demo pages, sections, services and images (this deletes content changed in the admin):

```
python manage.py seed_data --reset
```

## Install on a new computer

```
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

MySQL database settings (name, user, password) are in `.env`.
