// Funcra site script: language switch, mobile nav, header shadow, reveal, contact form.
// The initial language is set by the inline snippet in <head> (before paint);
// this file wires up the switch buttons.

(function () {
    var root = document.documentElement;

    function setLang(lang) {
        root.setAttribute('data-lang', lang);
        root.setAttribute('lang', lang);
        try { localStorage.setItem('funcra-lang', lang); } catch (e) {}
    }

    document.addEventListener('DOMContentLoaded', function () {
        document.querySelectorAll('.lang-switch [data-set]').forEach(function (btn) {
            btn.addEventListener('click', function () { setLang(btn.getAttribute('data-set')); });
        });

        // Mobile navigation
        var hamburger = document.querySelector('.hamburger');
        var menu = document.querySelector('.nav-menu');
        if (hamburger && menu) {
            hamburger.addEventListener('click', function () {
                var open = menu.classList.toggle('active');
                hamburger.classList.toggle('active', open);
                hamburger.setAttribute('aria-expanded', open ? 'true' : 'false');
            });
            menu.querySelectorAll('.nav-link').forEach(function (link) {
                link.addEventListener('click', function () {
                    menu.classList.remove('active');
                    hamburger.classList.remove('active');
                    hamburger.setAttribute('aria-expanded', 'false');
                });
            });
        }

        // Header border once scrolled
        var header = document.querySelector('.header');
        if (header) {
            var onScroll = function () { header.classList.toggle('scrolled', window.scrollY > 8); };
            window.addEventListener('scroll', onScroll, { passive: true });
            onScroll();
        }

        // Reveal on scroll
        var items = document.querySelectorAll('.reveal');
        if ('IntersectionObserver' in window) {
            var io = new IntersectionObserver(function (entries) {
                entries.forEach(function (entry) {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('visible');
                        io.unobserve(entry.target);
                    }
                });
            }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });
            items.forEach(function (el) { io.observe(el); });
        } else {
            items.forEach(function (el) { el.classList.add('visible'); });
        }

        // Footer year
        document.querySelectorAll('[data-year]').forEach(function (el) {
            el.textContent = String(new Date().getFullYear());
        });

        // Contact form (Formspree)
        var form = document.getElementById('contactForm');
        if (form) {
            var params = new URLSearchParams(window.location.search);
            if (params.get('success') === 'true') {
                var ok = document.createElement('div');
                ok.className = 'success-message';
                ok.textContent = root.getAttribute('data-lang') === 'ja'
                    ? '送信しました。ありがとうございます。折り返しご連絡します。'
                    : 'Thank you for your message. We will get back to you soon.';
                form.parentNode.insertBefore(ok, form);
                window.history.replaceState({}, document.title, window.location.pathname);
            }
            form.addEventListener('submit', function () {
                var email = form.querySelector('input[name="email"]');
                var replyTo = form.querySelector('input[name="_replyto"]');
                if (email && replyTo) replyTo.value = email.value;
                var btn = form.querySelector('.submit-btn');
                if (btn) btn.disabled = true;
            });
        }
    });
})();
