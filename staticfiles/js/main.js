/* ============================================================
   ShopHub - Main JavaScript
   AJAX cart, toast notifications, UI interactions
   ============================================================ */

'use strict';

/* ---------- Toast Notification System ---------- */
const Toast = (() => {
  let container;

  function getContainer() {
    if (!container) {
      container = document.createElement('div');
      container.id = 'toast-container';
      document.body.appendChild(container);
    }
    return container;
  }

  const icons = {
    success: 'bi-check-circle-fill',
    error:   'bi-x-circle-fill',
    warning: 'bi-exclamation-triangle-fill',
    info:    'bi-info-circle-fill',
  };

  function show(message, type = 'info', duration = 3500) {
    const c = getContainer();
    const el = document.createElement('div');
    el.className = `toast-item toast-${type}`;
    el.innerHTML = `
      <i class="bi ${icons[type] || icons.info} toast-icon"></i>
      <span>${message}</span>
    `;
    c.appendChild(el);

    // Auto-remove
    setTimeout(() => {
      el.classList.add('toast-exit');
      el.addEventListener('animationend', () => el.remove(), { once: true });
    }, duration);

    // Click to dismiss
    el.addEventListener('click', () => {
      el.classList.add('toast-exit');
      el.addEventListener('animationend', () => el.remove(), { once: true });
    });
  }

  return { show, success: (m) => show(m, 'success'), error: (m) => show(m, 'error'), warning: (m) => show(m, 'warning'), info: (m) => show(m, 'info') };
})();

/* ---------- CSRF Helper ---------- */
function getCookie(name) {
  let value = null;
  document.cookie.split(';').forEach(c => {
    const [k, v] = c.trim().split('=');
    if (k === name) value = decodeURIComponent(v);
  });
  return value;
}

const csrfToken = () => getCookie('csrftoken') || document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';

/* ---------- Cart Badge Update ---------- */
function updateCartBadge(count) {
  const navbar = document.querySelector('.navbar');
  if (!navbar) return;

  let badge = document.getElementById('cart-badge');
  const cartLink = navbar.querySelector('a[href*="/cart/"]');
  if (!cartLink) return;

  if (count > 0) {
    if (!badge) {
      badge = document.createElement('span');
      badge.id = 'cart-badge';
      badge.className = 'position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger';
      cartLink.style.position = 'relative';
      cartLink.appendChild(badge);
    }
    badge.textContent = count;
    badge.classList.add('bump');
    badge.addEventListener('animationend', () => badge.classList.remove('bump'), { once: true });
  } else if (badge) {
    badge.remove();
  }
}

/* ---------- AJAX Add-to-Cart ---------- */
function initAddToCart() {
  document.addEventListener('submit', async (e) => {
    const form = e.target;
    if (!form.classList.contains('add-to-cart-form')) return;

    e.preventDefault();

    const btn = form.querySelector('[type=submit]');
    const originalHTML = btn ? btn.innerHTML : '';
    if (btn) {
      btn.classList.add('btn-loading');
      btn.innerHTML = '<i class="bi bi-cart-plus"></i> Adding...';
    }

    const formData = new FormData(form);

    try {
      const res = await fetch(form.action, {
        method: 'POST',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'X-CSRFToken': csrfToken(),
        },
        body: formData,
      });

      const data = await res.json();

      if (res.ok && data.success) {
        Toast.success(data.message || 'Added to cart!');
        updateCartBadge(data.cart_count || 0);
      } else {
        Toast.error(data.error || 'Could not add to cart.');
      }
    } catch {
      Toast.error('Network error. Please try again.');
    } finally {
      if (btn) {
        btn.classList.remove('btn-loading');
        btn.innerHTML = originalHTML;
      }
    }
  });
}

/* ---------- AJAX Cart Update (quantity change) ---------- */
function initCartUpdate() {
  document.addEventListener('change', async (e) => {
    const input = e.target;
    if (!input.classList.contains('qty-input')) return;

    const form = input.closest('.cart-update-form');
    if (!form) return;

    const formData = new FormData(form);

    try {
      const res = await fetch(form.action, {
        method: 'POST',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'X-CSRFToken': csrfToken(),
        },
        body: formData,
      });

      if (res.ok) {
        const data = await res.json();
        updateCartBadge(data.cart_count || 0);
        // Reload page to update subtotals
        window.location.reload();
      } else {
        Toast.error('Could not update cart.');
      }
    } catch {
      Toast.error('Network error.');
    }
  });
}

/* ---------- Quantity +/- Buttons ---------- */
function initQtyButtons() {
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('.qty-minus, .qty-plus');
    if (!btn) return;

    const group = btn.closest('.input-group');
    if (!group) return;

    const input = group.querySelector('.qty-input');
    if (!input) return;

    const min = parseInt(input.min) || 1;
    const max = parseInt(input.max) || 9999;
    let val = parseInt(input.value) || 1;

    if (btn.classList.contains('qty-minus')) {
      val = Math.max(min, val - 1);
    } else {
      val = Math.min(max, val + 1);
    }

    input.value = val;

    // Trigger change for cart-update-forms
    if (input.classList.contains('qty-input')) {
      input.dispatchEvent(new Event('change', { bubbles: true }));
    }
  });
}

/* ---------- Auto-dismiss Django alert messages ---------- */
function initAutoDismissMessages() {
  const alerts = document.querySelectorAll('.alert-dismissible');
  alerts.forEach(alert => {
    setTimeout(() => {
      const closeBtn = alert.querySelector('.btn-close');
      if (closeBtn) closeBtn.click();
      else alert.remove();
    }, 5000);
  });
}

/* ---------- Product Image Gallery ---------- */
function initProductGallery() {
  const thumbnails = document.querySelectorAll('.img-thumbnail[data-slide-to]');
  thumbnails.forEach(thumb => {
    thumb.addEventListener('click', () => {
      const carouselEl = document.getElementById('productCarousel');
      if (!carouselEl) return;
      const bsCarousel = bootstrap.Carousel.getOrCreateInstance(carouselEl);
      bsCarousel.to(parseInt(thumb.dataset.slideTo));
    });
  });
}

/* ---------- Confirm Delete ---------- */
function initConfirmDelete() {
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', (e) => {
      if (!window.confirm(el.dataset.confirm || 'Are you sure?')) {
        e.preventDefault();
      }
    });
  });
}

/* ---------- Sticky Navbar Scroll Shadow ---------- */
function initNavbarScroll() {
  const navbar = document.querySelector('.navbar');
  if (!navbar) return;
  window.addEventListener('scroll', () => {
    navbar.style.boxShadow = window.scrollY > 10
      ? '0 2px 16px rgba(0,0,0,0.15)'
      : '0 1px 4px rgba(0,0,0,0.07)';
  }, { passive: true });
}

/* ---------- Active Nav Link ---------- */
function highlightActiveNav() {
  const path = window.location.pathname;
  document.querySelectorAll('.navbar .nav-link').forEach(link => {
    if (link.getAttribute('href') && path.startsWith(link.getAttribute('href')) && link.getAttribute('href') !== '/') {
      link.classList.add('active');
    }
  });
}

/* ---------- Back to Top Button ---------- */
function initBackToTop() {
  const btn = document.createElement('button');
  btn.id = 'back-to-top';
  btn.innerHTML = '<i class="bi bi-arrow-up"></i>';
  btn.title = 'Back to top';
  btn.style.cssText = `
    position: fixed; bottom: 5rem; right: 1.5rem;
    width: 42px; height: 42px; border-radius: 50%;
    background: var(--primary); color: #fff; border: none;
    display: none; align-items: center; justify-content: center;
    font-size: 1.1rem; cursor: pointer; z-index: 1000;
    box-shadow: 0 4px 12px rgba(13,110,253,0.35);
    transition: opacity 0.3s, transform 0.3s;
  `;
  document.body.appendChild(btn);

  window.addEventListener('scroll', () => {
    btn.style.display = window.scrollY > 400 ? 'flex' : 'none';
  }, { passive: true });

  btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
}

/* ---------- Search Input Clear ---------- */
function initSearchClear() {
  const searchInput = document.querySelector('.navbar input[name="q"]');
  if (!searchInput) return;

  searchInput.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      searchInput.value = '';
      searchInput.blur();
    }
  });
}

/* ---------- Price Range Validation ---------- */
function initPriceRange() {
  const filterForm = document.querySelector('form[action*="products"]');
  if (!filterForm) return;

  filterForm.addEventListener('submit', (e) => {
    const min = parseFloat(filterForm.querySelector('[name=min_price]')?.value);
    const max = parseFloat(filterForm.querySelector('[name=max_price]')?.value);
    if (min && max && min > max) {
      e.preventDefault();
      Toast.warning('Minimum price cannot exceed maximum price.');
    }
  });
}

/* ---------- Bootstrap Messages to Toasts ---------- */
function convertDjangoMessages() {
  const messagesDiv = document.getElementById('django-messages-data');
  if (!messagesDiv) return;

  messagesDiv.querySelectorAll('[data-message]').forEach(el => {
    const type = el.dataset.type || 'info';
    const msg  = el.dataset.message;
    const toastType = type === 'error' ? 'error'
      : type === 'success' ? 'success'
      : type === 'warning' ? 'warning'
      : 'info';
    Toast.show(msg, toastType);
  });
}

/* ---------- Init All ---------- */
document.addEventListener('DOMContentLoaded', () => {
  initAddToCart();
  initCartUpdate();
  initQtyButtons();
  initAutoDismissMessages();
  initProductGallery();
  initConfirmDelete();
  initNavbarScroll();
  highlightActiveNav();
  initBackToTop();
  initSearchClear();
  initPriceRange();
  convertDjangoMessages();
});
