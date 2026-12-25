/* سازگار صنعت کاسپین — رفتار سمت کاربر
   جاوااسکریپت ساده و بدون وابستگی (سازگار با مرورگرهای قدیمی‌تر).
   سایت بدون این فایل هم کامل کار می‌کند؛ این‌ها فقط بهبود تجربه‌اند. */
(function () {
  'use strict';

  var root = document.documentElement;
  // به CSS خبر می‌دهیم که اسکریپت اجرا شده (برای کنار گذاشتن راه‌حل جایگزین نمایش محتوا)
  root.setAttribute('data-ready', '1');

  function $(selector, context) {
    return (context || document).querySelector(selector);
  }

  function $$(selector, context) {
    return Array.prototype.slice.call((context || document).querySelectorAll(selector));
  }

  function setClass(element, name, on) {
    if (on) {
      element.classList.add(name);
    } else {
      element.classList.remove(name);
    }
  }

  function isKey(event, name, code) {
    return event.key === name || event.keyCode === code;
  }

  var reduceMotion = false;
  try {
    reduceMotion = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  } catch (e) { /* ignore */ }

  /* ---------- سایه‌ی هدر هنگام اسکرول ---------- */
  var header = $('.hdr');
  if (header) {
    var onScroll = function () {
      setClass(header, 'is-stuck', (window.pageYOffset || root.scrollTop || 0) > 8);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, false);
  }

  /* ---------- منوی موبایل ---------- */
  var drawer = $('#drawer');
  var burger = $('.hdr__burger');
  if (drawer && burger) {
    var lastFocus = null;

    var drawerFocusables = function () {
      return $$('a[href], button:not([disabled])', drawer);
    };

    var closeDrawer = function (restoreFocus) {
      drawer.classList.remove('is-open');
      root.classList.remove('no-scroll');
      burger.setAttribute('aria-expanded', 'false');
      if (restoreFocus !== false && lastFocus && lastFocus.focus) {
        lastFocus.focus();
      }
    };

    var openDrawer = function () {
      lastFocus = document.activeElement;
      drawer.classList.add('is-open');
      root.classList.add('no-scroll');
      burger.setAttribute('aria-expanded', 'true');
      var items = drawerFocusables();
      if (items.length) {
        items[0].focus();
      }
    };

    burger.addEventListener('click', openDrawer, false);

    var closeButton = $('.drawer__close', drawer);
    if (closeButton) {
      closeButton.addEventListener('click', function () { closeDrawer(); }, false);
    }

    $$('a', drawer).forEach(function (link) {
      link.addEventListener('click', function () { closeDrawer(false); }, false);
    });

    document.addEventListener('keydown', function (event) {
      if (!drawer.classList.contains('is-open')) {
        return;
      }
      if (isKey(event, 'Escape', 27)) {
        closeDrawer();
        return;
      }
      if (isKey(event, 'Tab', 9)) {
        var items = drawerFocusables();
        if (!items.length) {
          return;
        }
        var first = items[0];
        var last = items[items.length - 1];
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first.focus();
        }
      }
    }, false);

    window.addEventListener('resize', function () {
      if (window.innerWidth >= 1024 && drawer.classList.contains('is-open')) {
        closeDrawer(false);
      }
    }, false);
  }

  /* ---------- نمایش تدریجی بخش‌ها هنگام اسکرول ---------- */
  var revealItems = $$('.reveal');
  if (revealItems.length) {
    if ('IntersectionObserver' in window && !reduceMotion) {
      var observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-in');
            observer.unobserve(entry.target);
          }
        });
      }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 });
      revealItems.forEach(function (item) { observer.observe(item); });
    } else {
      revealItems.forEach(function (item) { item.classList.add('is-in'); });
    }
  }

  /* ---------- فیلتر پروژه‌ها بر اساس دسته‌بندی ---------- */
  var filterBar = $('[data-filter-bar]');
  var filterList = $('[data-filter-list]');
  if (filterBar && filterList) {
    var filterButtons = $$('[data-filter]', filterBar);
    var filterCards = $$('[data-cat]', filterList);
    filterBar.removeAttribute('hidden');

    filterButtons.forEach(function (button) {
      button.addEventListener('click', function () {
        var key = button.getAttribute('data-filter');
        filterButtons.forEach(function (other) {
          var active = other === button;
          setClass(other, 'is-on', active);
          other.setAttribute('aria-pressed', active ? 'true' : 'false');
        });
        filterCards.forEach(function (card) {
          var show = key === 'all' || card.getAttribute('data-cat') === key;
          if (show) {
            card.removeAttribute('hidden');
            card.classList.add('is-in');
          } else {
            card.setAttribute('hidden', '');
          }
        });
      }, false);
    });
  }

  /* ---------- نمایش بزرگ تصاویر (گالری پروژه و گواهینامه‌ها) ---------- */
  var template = document.getElementById('lightbox-template');
  var lightboxLinks = $$('a[data-lightbox]');
  if (template && template.content && lightboxLinks.length) {
    var box = null;
    var boxImage = null;
    var boxOpener = null;
    var index = 0;

    var showImage = function (next) {
      index = (next + lightboxLinks.length) % lightboxLinks.length;
      var link = lightboxLinks[index];
      boxImage.src = link.getAttribute('href');
      boxImage.alt = link.getAttribute('data-alt') || '';
    };

    var closeLightbox = function () {
      if (!box) {
        return;
      }
      document.removeEventListener('keydown', onLightboxKey, false);
      if (box.parentNode) {
        box.parentNode.removeChild(box);
      }
      root.classList.remove('no-scroll');
      box = null;
      boxImage = null;
      if (boxOpener && boxOpener.focus) {
        boxOpener.focus();
      }
    };

    var onLightboxKey = function (event) {
      if (!box) {
        return;
      }
      if (isKey(event, 'Escape', 27)) {
        closeLightbox();
      } else if (isKey(event, 'ArrowLeft', 37)) {
        // صفحه راست‌به‌چپ است: پیکان چپ یعنی تصویر بعدی
        event.preventDefault();
        showImage(index + 1);
      } else if (isKey(event, 'ArrowRight', 39)) {
        event.preventDefault();
        showImage(index - 1);
      } else if (isKey(event, 'Tab', 9)) {
        var buttons = $$('button:not([hidden])', box);
        if (buttons.length) {
          var first = buttons[0];
          var last = buttons[buttons.length - 1];
          if (event.shiftKey && document.activeElement === first) {
            event.preventDefault();
            last.focus();
          } else if (!event.shiftKey && document.activeElement === last) {
            event.preventDefault();
            first.focus();
          } else if (buttons.indexOf(document.activeElement) === -1) {
            event.preventDefault();
            first.focus();
          }
        }
      }
    };

    var openLightbox = function (startIndex) {
      var source = template.content.querySelector('.lb');
      if (!source) {
        return false;
      }
      boxOpener = document.activeElement;
      box = source.cloneNode(true);
      boxImage = $('img', box);
      if (lightboxLinks.length < 2) {
        $$('.lb__nav', box).forEach(function (nav) { nav.setAttribute('hidden', ''); });
      }
      box.addEventListener('click', function (event) {
        var target = event.target;
        while (target && target !== box && !(target.getAttribute && target.getAttribute('data-lb'))) {
          target = target.parentNode;
        }
        var action = target && target !== box ? target.getAttribute('data-lb') : (event.target === box ? 'close' : '');
        if (action === 'close') {
          closeLightbox();
        } else if (action === 'next') {
          showImage(index + 1);
        } else if (action === 'prev') {
          showImage(index - 1);
        }
      }, false);
      document.body.appendChild(box);
      root.classList.add('no-scroll');
      showImage(startIndex);
      document.addEventListener('keydown', onLightboxKey, false);
      var closer = $('.lb__close', box);
      if (closer) {
        closer.focus();
      }
      return true;
    };

    lightboxLinks.forEach(function (link, position) {
      link.addEventListener('click', function (event) {
        // کلیک با کلید Ctrl/⌘ یا دکمهٔ میانی: رفتار پیش‌فرض مرورگر (باز شدن تصویر در زبانهٔ جدید)
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.button === 1) {
          return;
        }
        if (openLightbox(position)) {
          event.preventDefault();
        }
      }, false);
    });
  }

  /* ---------- فرم تماس ---------- */
  var form = $('[data-contact-form]');
  if (form) {
    var submit = $('button[type="submit"]', form);
    var submitHtml = submit ? submit.innerHTML : '';

    var resetSubmit = function () {
      form.removeAttribute('data-sending');
      if (submit) {
        submit.disabled = false;
        submit.removeAttribute('aria-busy');
        submit.innerHTML = submitHtml;
      }
    };

    form.addEventListener('submit', function (event) {
      if (form.getAttribute('data-sending')) {
        // جلوگیری از ارسال دوباره با کلیک پشت‌سرهم
        event.preventDefault();
        return;
      }
      form.setAttribute('data-sending', '1');
      if (submit) {
        submit.setAttribute('aria-busy', 'true');
        // غیرفعال‌کردن دکمه بعد از شروع ارسال فرم
        window.setTimeout(function () {
          submit.disabled = true;
          submit.textContent = 'در حال ارسال…';
        }, 0);
      }
    }, false);

    // بازگشت با دکمهٔ «برگشت» مرورگر (صفحهٔ کش‌شده): دکمه دوباره فعال شود
    window.addEventListener('pageshow', function (event) {
      if (event.persisted || form.getAttribute('data-sending')) {
        resetSubmit();
      }
    }, false);

    // اگر خطایی وجود دارد یا پیام با موفقیت ثبت شده، کاربر را به همان بخش ببریم
    var invalid = $('.has-error .input', form);
    var feedback = $('.alert', form.parentNode);
    var target = invalid || feedback;
    if (target) {
      var behavior = reduceMotion ? 'auto' : 'smooth';
      try {
        (feedback || target).scrollIntoView({ behavior: behavior, block: 'center' });
      } catch (e) { /* مرورگرهای قدیمی */ }
      if (invalid && invalid.focus) {
        try { invalid.focus({ preventScroll: true }); } catch (e2) { invalid.focus(); }
      }
    }
    // پس از نمایش پیام موفقیت، پارامتر ?sent=1 از نشانی برداشته شود تا با تازه‌سازی صفحه دوباره نمایش داده نشود
    if (feedback && feedback.className.indexOf('alert--ok') !== -1 && window.history && history.replaceState) {
      try {
        history.replaceState(null, '', window.location.pathname + '#contact-form');
      } catch (e3) { /* ignore */ }
    }
  }
})();
