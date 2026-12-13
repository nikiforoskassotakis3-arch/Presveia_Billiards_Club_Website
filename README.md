# Presveia Billiards Club

A Django website and online pro shop for Presveia Billiards Club, a pool club at Leof. Kifisias 265, Athens.

**Live site:** https://pithoski.pythonanywhere.com
**Repository:** https://github.com/nikiforoskassotakis3-arch/Presveia_Billiards_Club_Website
**Demo accounts:** one admin, one power user  and one regular user. 

## Features

### For visitors and customers
**Catalogue**: products with photos, organised in categories and sub-categories.
**Search and filters**: search by name or brand, then filter by brand and price.
**Accounts**: registration with validation, login and logout, view and edit profile.
**Personal dashboard**: the profile page shows your recently viewed products, your ratings and your orders.
**Shopping cart and orders**: a cart kept in the session, checkout (logged-in users) that saves an order with its lines, and an order history. 
**Star ratings**: 1–5 stars, sent with jQuery AJAX without reloading the page, one rating per user per product, average shown on the product page.
**Recommender**: "Recommended for you" on the home and product pages. It suggests products from the categories you viewed or rated, leaves out products you have already viewed, and shows the best-rated first.
**Tournaments**: upcoming club tournaments with date, entry fee and spots left; logged-in members can sign up and cancel.

### For staff
**Power Users**: add, edit and delete products (with photos), categories and tournaments** from the site's own management pages.
**Admins**: everything Power Users can do, plus manage users (create, edit, delete, change role) and the analytics dashboard.
**Analytics dashboard** (admins only): orders and revenue with a 30-day chart, top 5 best-selling products, top 5 highest-rated products and most viewed categories. 
Every staff page checks the role on the server. A user without the right role gets **403 Forbidden**, even when typing the address directly.


## Technology
**Back end:** Python 3.13, Django 5.2 LTS, SQLite
**Front end:** HTML, CSS, Bootstrap 5.3, Bootstrap Icons, jQuery 3.7, Chart.js 4
**Hosting:** PythonAnywhere (HTTPS)


### Models
Nine models of my own, linked to each other and to Django's User:
Category (with a parent for sub-categories), Item, ItemView, SearchTerm, Order, OrderItem, Rating, Tournament and TournamentEntry.

## Security
**CSRF:** every POST form and AJAX request sends Django's CSRF token. Actions that change data (cart, checkout, ratings, sign-ups, logout) accept POST only.
**SQL injection:** all database access goes through the Django ORM, which uses parameterised queries.
**XSS:** templates auto-escape all variables.
**Access control:** @login_required on private pages, role checks (403) on staff pages, and users can only see or change their own profile, orders and ratings (other users' orders return 404).
**Validation:** unique email, prices not negative, ratings 1–5, tournament dates in the future, one rating per user per product and one sign-up per user per tournament.
**Deployment:** `SECRET_KEY` and `DEBUG` come from a `.env` file that is not in Git; on the live site `DEBUG=False`, HTTPS redirect, secure cookies and HSTS are on.


## Use of AI tools
I used Claude as a learning and coding assistant. I didnt just blindly copy paste code, I used it to plan the work step by step, explain Django concepts, write and review parts of the code, debug errors and guide the deployment. I tested every feature, reviewed and studied the code, and can explain how each part works.
