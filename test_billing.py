{% extends "base.html" %}
{% block title %}Smart Grocery Cart &mdash; Scan-Free Checkout{% endblock %}

{% block content %}
<section class="hero">
    <div class="hero__text">
        <span class="eyebrow">Computer Vision · No Barcodes</span>
        <h1>Drop it in the cart.<br>Watch the bill write itself.</h1>
        <p class="hero__subtitle">
            Smart Grocery Cart uses a live camera and on-device object detection
            to recognise every item the moment it lands in your trolley &mdash;
            no scanning, no queueing, no checkout counter.
        </p>
        <div class="hero__actions">
            <a href="{{ url_for('main.welcome') }}" class="btn btn--primary btn--lg">Start Scanning</a>
            <a href="#how-it-works" class="btn btn--ghost btn--lg">See how it works</a>
        </div>
        <div class="hero__stats">
            <div><strong>0</strong><span>Barcodes scanned</span></div>
            <div><strong>&lt;1s</strong><span>Detection latency</span></div>
            <div><strong>100%</strong><span>Vision-based billing</span></div>
        </div>
    </div>
    <div class="hero__visual">
        <div class="cart-card">
            <div class="cart-card__header">
                <span class="dot dot--live"></span> Live Camera Feed
            </div>
            <div class="cart-card__frame">
                <div class="scan-box scan-box--1">Milk 40 <em>98%</em></div>
                <div class="scan-box scan-box--2">Bread 42 <em>95%</em></div>
                <div class="scan-box scan-box--3">Apple 30 <em>91%</em></div>
            </div>
            <div class="cart-card__bill">
                <span>Running Total</span>
                <strong>Rs. 112.00</strong>
            </div>
        </div>
    </div>
</section>

<section class="section" id="how-it-works">
    <h2 class="section__title">How it works</h2>
    <div class="steps">
        <div class="step">
            <span class="step__num">Place</span>
            <h3>Place the item</h3>
            <p>Put any product into the smart cart. The onboard camera sees it instantly.</p>
        </div>
        <div class="step">
            <span class="step__num">Detect</span>
            <h3>YOLO detects it</h3>
            <p>A YOLOv8 model identifies the product and tracks it so it's never double-counted.</p>
        </div>
        <div class="step">
            <span class="step__num">Bill</span>
            <h3>Bill updates live</h3>
            <p>Quantity and price appear on your dashboard the moment the object settles in the cart.</p>
        </div>
        <div class="step">
            <span class="step__num">Checkout</span>
            <h3>Walk out with a receipt</h3>
            <p>End your session and download a PDF invoice &mdash; no line, no counter.</p>
        </div>
    </div>
</section>

<section class="section section--alt">
    <h2 class="section__title">Built for real shopping trips</h2>
    <div class="features">
        <div class="feature-card">
            <h3>Smart object tracking</h3>
            <p>Every product gets a tracking ID. Take it out, the quantity drops; put it back, it comes right back &mdash; no duplicate counting.</p>
        </div>
        <div class="feature-card">
            <h3>Label &amp; expiry OCR</h3>
            <p>Optical character recognition reads brand names, MRP, and expiry dates straight off the packaging when needed.</p>
        </div>
        <div class="feature-card">
            <h3>Live confidence scores</h3>
            <p>See exactly how sure the model is about every detected product, right on your dashboard.</p>
        </div>
        <div class="feature-card">
            <h3>Instant PDF receipts</h3>
            <p>End your shopping session and download a clean, itemised invoice in seconds.</p>
        </div>
        <div class="feature-card">
            <h3>Admin-managed catalogue</h3>
            <p>Store staff add products, prices and images from a dedicated admin panel &mdash; no code changes required.</p>
        </div>
        <div class="feature-card">
            <h3>Any webcam, zero new hardware</h3>
            <p>Works with a laptop webcam or any external/USB camera &mdash; ready for future in-cart hardware too.</p>
        </div>
    </div>
</section>

<section class="cta">
    <h2>Ready to skip the checkout line?</h2>
    <a href="{{ url_for('main.welcome') }}" class="btn btn--primary btn--lg">Start Scanning</a>
</section>
{% endblock %}
