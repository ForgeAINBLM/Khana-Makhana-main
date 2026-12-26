# Khana Makhana (customer shopfront)

The public shop: browse, cart, orders, reviews, Our story, Contact us.

One of three linked sites: `Khana-Makhana-main` (shop), `khana-makhana-admin` (admin) and `khana-makhana-extra` (partners). Each is a Cloudflare Worker, and all three use the same D1 database, `khana-makhana` (already created), so a change in admin shows in the shop.

## One-time setup in Cloudflare
1. Workers & Pages → Create → Import a repository → pick this repo.
2. Project name: `khana-makhana-main` (keep this exact name, the sites link to each other by it).
3. Build command: leave empty. Deploy command: `npx wrangler deploy`.

The site opens at https://khana-makhana-main.vg-strikes.workers.dev. Every push to `main` redeploys it.

## Admin password
Stored scrambled in the database, never in this repo. To change it, add a **Secret** named `ADMIN_PASSWORD` with the same value to all three Workers (Settings → Variables and Secrets).

## Changing the code
`public/` and `src/` are generated. The originals are in `Khana-Makhana-main/kit`. With the three repos side by side, edit there, run `python3 khana-makhana-main/kit/tools/build.py`, then commit and push all three.

Shoppers’ names, phones and addresses are never stored: they go only into the WhatsApp message the buyer sends.

## Taking payments online
The shop is ready for Razorpay and PhonePe. Until keys are added, buyers pay on delivery, or by UPI QR if a UPI ID is saved in Shop details.

1. Open an account with the gateway and finish its business checks.
2. In Cloudflare, open the `khana-makhana-main` project → Settings → Variables and Secrets, and add these as **Secrets**:
   - **Razorpay:** `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`
   - **PhonePe:** `PHONEPE_CLIENT_ID`, `PHONEPE_CLIENT_SECRET`, `PHONEPE_CLIENT_VERSION`, `PHONEPE_WEBHOOK_USER`, `PHONEPE_WEBHOOK_PASS` (and `PHONEPE_TEST` = `1` while using test keys)
3. In the gateway's dashboard, add a webhook:
   - **Razorpay:** `https://khana-makhana-main.vg-strikes.workers.dev/api/pay/hook/razorpay`, events `order.paid` and `payment.captured`, with the same webhook secret
   - **PhonePe:** `https://khana-makhana-main.vg-strikes.workers.dev/api/pay/hook/phonepe`, event `checkout.order.completed`, with the same user name and password
4. “Pay online now” then appears at checkout. Make one test payment with test keys before using live keys.

If both are saved, `PAY_WITH` = `phonepe` chooses PhonePe. Never put keys in this repo or in admin. Other gateways can be added in `kit/shared/src/pay.js`. Refunds are made in the gateway's dashboard.
