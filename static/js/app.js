(function () {
  'use strict';

  document.documentElement.classList.add('js');

  var prefersReducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function ready(fn) {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', fn);
    } else {
      fn();
    }
  }

  ready(function () {
    initHeaderAndDropdowns();
    initSidebar();
    initPasswordToggles();
    initReveal();
    initCounters();
    initAlerts();
    initModals();
    initTables();
    initGridFilters();
    initSlotChips();
    initRoleTabs();
    initPasswordMatch();
    initSubmitLoading();
    initPrintButtons();
  });

  /* ---------------- Header, Mobile Nav & Dropdowns ---------------- */
  function initHeaderAndDropdowns() {
    var header = document.querySelector('.site-header');
    var navToggle = document.querySelector('.nav-toggle');
    var siteNav = document.querySelector('.site-nav');
    var navHasDropdown = document.querySelector('.nav-has-dropdown');
    var navDropdownToggle = document.querySelector('.nav-dropdown-toggle');

    function updateHeader() {
      if (header) header.classList.toggle('is-scrolled', window.scrollY > 24);
    }
    updateHeader();
    window.addEventListener('scroll', updateHeader, { passive: true });

    function setMobileNav(open) {
      if (!navToggle || !siteNav) return;
      siteNav.classList.toggle('open', open);
      navToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      navToggle.setAttribute('aria-label', open ? 'Close navigation menu' : 'Open navigation menu');
      navToggle.innerHTML = open
        ? '<i class="fas fa-xmark" aria-hidden="true"></i>'
        : '<i class="fas fa-bars" aria-hidden="true"></i>';
      if (!open) setNavDropdown(false);
    }

    function setNavDropdown(open) {
      if (!navHasDropdown || !navDropdownToggle) return;
      navHasDropdown.classList.toggle('open', open);
      navDropdownToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    }

    function closeAllMenuWraps(except) {
      document.querySelectorAll('.menu-wrap.open').forEach(function (wrap) {
        if (wrap !== except) {
          wrap.classList.remove('open');
          var btn = wrap.querySelector('[data-dropdown-toggle]');
          if (btn) btn.setAttribute('aria-expanded', 'false');
        }
      });
    }

    if (navToggle) {
      navToggle.addEventListener('click', function (e) {
        e.stopPropagation();
        setMobileNav(!(siteNav && siteNav.classList.contains('open')));
      });
    }

    if (navDropdownToggle && navHasDropdown) {
      navDropdownToggle.addEventListener('click', function (e) {
        e.stopPropagation();
        closeAllMenuWraps(null);
        setNavDropdown(!navHasDropdown.classList.contains('open'));
      });
    }

    document.querySelectorAll('[data-dropdown-toggle]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        var wrap = btn.closest('.menu-wrap');
        if (!wrap) return;
        var willOpen = !wrap.classList.contains('open');
        closeAllMenuWraps(wrap);
        setNavDropdown(false);
        wrap.classList.toggle('open', willOpen);
        btn.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
      });
    });

    if (siteNav) {
      siteNav.addEventListener('click', function (e) {
        if (e.target.closest('a') && window.innerWidth <= 1140) {
          setMobileNav(false);
        }
      });
    }

    document.addEventListener('click', function (e) {
      if (siteNav && !siteNav.contains(e.target) && navToggle && !navToggle.contains(e.target)) {
        setMobileNav(false);
      }
      if (navHasDropdown && !navHasDropdown.contains(e.target)) {
        setNavDropdown(false);
      }
      if (!e.target.closest('.menu-wrap')) {
        closeAllMenuWraps(null);
      }
    });

    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      var focusReturn = null;
      var openWrap = document.querySelector('.menu-wrap.open');
      if (openWrap) {
        focusReturn = openWrap.querySelector('[data-dropdown-toggle]');
        closeAllMenuWraps(null);
      }
      if (navHasDropdown && navHasDropdown.classList.contains('open')) {
        setNavDropdown(false);
        if (!focusReturn) focusReturn = navDropdownToggle;
      }
      if (siteNav && siteNav.classList.contains('open')) {
        setMobileNav(false);
        if (!focusReturn) focusReturn = navToggle;
      }
      if (focusReturn) focusReturn.focus();
    });

    window.addEventListener('resize', function () {
      if (window.innerWidth > 1140) {
        setMobileNav(false);
        setNavDropdown(false);
      }
      if (window.innerWidth > 1024) closeSidebar();
    });
  }

  /* ---------------- Dashboard Sidebar ---------------- */
  function closeSidebar() {
    var sidebar = document.querySelector('.app-sidebar');
    var overlay = document.querySelector('.sidebar-overlay');
    if (sidebar) sidebar.classList.remove('open');
    if (overlay) overlay.classList.remove('active');
    document.body.style.overflow = '';
  }

  function initSidebar() {
    var sidebar = document.querySelector('.app-sidebar');
    var layout = document.querySelector('.app-layout');
    var overlay = document.querySelector('.sidebar-overlay');
    if (!sidebar) return;

    function openSidebar() {
      sidebar.classList.add('open');
      if (overlay) overlay.classList.add('active');
      document.body.style.overflow = 'hidden';
    }

    document.querySelectorAll('[data-sidebar-open]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        if (sidebar.classList.contains('open')) closeSidebar();
        else openSidebar();
      });
    });

    document.querySelectorAll('[data-sidebar-close]').forEach(function (btn) {
      btn.addEventListener('click', closeSidebar);
    });

    if (overlay) overlay.addEventListener('click', closeSidebar);

    document.querySelectorAll('[data-sidebar-collapse]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        if (layout && window.innerWidth > 1024) layout.classList.toggle('sidebar-collapsed');
      });
    });

    sidebar.querySelectorAll('a.sidebar-item').forEach(function (link) {
      link.addEventListener('click', function () {
        if (window.innerWidth <= 1024) closeSidebar();
      });
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && sidebar.classList.contains('open')) {
        closeSidebar();
        var openBtn = document.querySelector('[data-sidebar-open]');
        if (openBtn) openBtn.focus();
      }
    });
  }

  /* ---------------- Password Visibility Toggle ---------------- */
  function initPasswordToggles() {
    document.querySelectorAll('.password-toggle').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        var wrap = btn.closest('.input-wrap');
        var input = wrap ? wrap.querySelector('input') : null;
        if (!input) return;
        var isPassword = input.type === 'password';
        input.type = isPassword ? 'text' : 'password';
        btn.setAttribute('aria-pressed', isPassword ? 'true' : 'false');
        btn.setAttribute('aria-label', isPassword ? 'Hide password' : 'Show password');
        var icon = btn.querySelector('i');
        if (icon) {
          icon.className = isPassword ? 'fas fa-eye-slash' : 'fas fa-eye';
        }
      });
    });
  }

  /* ---------------- Reveal on Scroll ---------------- */
  function initReveal() {
    var els = document.querySelectorAll('.reveal');
    if (!els.length) return;
    if (prefersReducedMotion || !('IntersectionObserver' in window)) {
      els.forEach(function (el) { el.classList.add('in-view'); });
      return;
    }
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in-view');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.06, rootMargin: '0px 0px -24px 0px' });
    els.forEach(function (el) { observer.observe(el); });
  }

  /* ---------------- Animated Counters ---------------- */
  function initCounters() {
    var counters = document.querySelectorAll('[data-count]');
    if (!counters.length) return;

    function runCounter(el) {
      if (el.dataset.counted) return;
      el.dataset.counted = '1';
      var target = parseInt(el.getAttribute('data-count'), 10);
      if (isNaN(target)) return;
      var suffix = el.getAttribute('data-suffix') || '';
      if (prefersReducedMotion || target === 0) {
        el.textContent = target + suffix;
        return;
      }
      var duration = 1050;
      var start = null;
      function step(ts) {
        if (!start) start = ts;
        var p = Math.min((ts - start) / duration, 1);
        var eased = 1 - Math.pow(1 - p, 3);
        el.textContent = Math.round(target * eased) + suffix;
        if (p < 1) requestAnimationFrame(step);
        else el.textContent = target + suffix;
      }
      requestAnimationFrame(step);
    }

    if (!('IntersectionObserver' in window)) {
      counters.forEach(runCounter);
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          runCounter(entry.target);
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.2 });
    counters.forEach(function (el) { io.observe(el); });
  }

  /* ---------------- Alerts & Toast Auto-Dismiss ---------------- */
  function initAlerts() {
    function dismiss(alert) {
      if (!alert || alert.classList.contains('is-hiding')) return;
      alert.classList.add('is-hiding');
      setTimeout(function () {
        if (alert.parentNode) alert.parentNode.removeChild(alert);
      }, 360);
    }

    document.querySelectorAll('.alert').forEach(function (alert) {
      var closeBtn = alert.querySelector('.alert-close');
      if (closeBtn) {
        closeBtn.addEventListener('click', function () { dismiss(alert); });
      }
      if (alert.closest('.toast-stack')) {
        var remaining = 6500;
        var started = Date.now();
        var timer = setTimeout(function () { dismiss(alert); }, remaining);

        alert.addEventListener('mouseenter', function () {
          if (alert.classList.contains('is-hiding')) return;
          clearTimeout(timer);
          remaining = Math.max(1200, remaining - (Date.now() - started));
        });
        alert.addEventListener('mouseleave', function () {
          if (alert.classList.contains('is-hiding')) return;
          started = Date.now();
          timer = setTimeout(function () { dismiss(alert); }, remaining);
        });
      }
    });
  }

  /* ---------------- Modals ---------------- */
  function initModals() {
    function openModal(modal) {
      if (!modal) return;
      document.querySelectorAll('.modal-overlay.active').forEach(function (m) {
        if (m !== modal) m.classList.remove('active');
      });
      modal.classList.add('active');
      document.body.style.overflow = 'hidden';
      var focusTarget = modal.querySelector('input:not([type="hidden"]), select, textarea, button, a');
      if (focusTarget) setTimeout(function () { focusTarget.focus(); }, 60);
    }

    function closeModal(modal) {
      if (!modal) return;
      modal.classList.remove('active');
      if (!document.querySelector('.modal-overlay.active')) {
        document.body.style.overflow = '';
      }
    }

    document.querySelectorAll('[data-modal-target], [data-modal]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        var selector = btn.getAttribute('data-modal-target') || btn.getAttribute('data-modal');
        if (!selector) return;
        if (selector.charAt(0) !== '#' && selector.charAt(0) !== '.') selector = '#' + selector;
        var modal = document.querySelector(selector);
        if (!modal) return;
        e.preventDefault();

        var confirmAction = btn.getAttribute('data-confirm-action');
        if (confirmAction) {
          modal.querySelectorAll('[data-confirm-link]').forEach(function (link) {
            link.setAttribute('href', confirmAction);
          });
          modal.querySelectorAll('[data-confirm-form]').forEach(function (form) {
            form.setAttribute('action', confirmAction);
          });
        }
        var title = btn.getAttribute('data-confirm-title');
        if (title) {
          modal.querySelectorAll('[data-confirm-subject]').forEach(function (el) {
            el.textContent = title;
          });
        }
        openModal(modal);
      });
    });

    document.querySelectorAll('[data-modal-close]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        closeModal(btn.closest('.modal-overlay'));
      });
    });

    document.querySelectorAll('.modal-overlay').forEach(function (overlay) {
      overlay.addEventListener('click', function (e) {
        if (e.target === overlay) closeModal(overlay);
      });
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        document.querySelectorAll('.modal-overlay.active').forEach(closeModal);
      }
    });
  }

  /* ---------------- Tables: Search, Filter, Sort, Pagination, CSV ---------------- */
  function initTables() {
    var cards = document.querySelectorAll('.table-card[data-paginate]');

    cards.forEach(function (card) {
      var tbody = card.querySelector('tbody');
      if (!tbody) return;
      var pageSize = parseInt(card.getAttribute('data-paginate'), 10) || 10;
      var rows = Array.prototype.slice.call(tbody.querySelectorAll('tr')).filter(function (r) {
        return !r.hasAttribute('data-empty-row');
      });
      var emptyRow = tbody.querySelector('[data-empty-row]');
      var state = { page: 1, query: '', status: 'all' };
      var colCount = card.querySelectorAll('thead th').length || 1;

      var footer = document.createElement('div');
      footer.className = 'table-pagination';
      footer.innerHTML = '<span class="pagination-info"></span><div class="pagination-pages"></div>';
      card.appendChild(footer);

      var noResultRow = document.createElement('tr');
      noResultRow.className = 'search-no-results';
      noResultRow.style.display = 'none';
      noResultRow.innerHTML = '<td colspan="' + colCount + '"><div class="empty-state-sm"><i class="fas fa-magnifying-glass"></i><h4>No matching records</h4><p>Try adjusting your search or filter criteria.</p></div></td>';

      function getFiltered() {
        var q = state.query.toLowerCase();
        var st = state.status.toLowerCase();
        return rows.filter(function (row) {
          var rowStatus = (row.getAttribute('data-status') || '').toLowerCase();
          var matchStatus = !st || st === 'all' || rowStatus === st;
          var matchQuery = !q || row.textContent.toLowerCase().indexOf(q) !== -1;
          return matchStatus && matchQuery;
        });
      }

      function render() {
        var filtered = getFiltered();
        var total = filtered.length;
        var pages = Math.max(1, Math.ceil(total / pageSize));
        if (state.page > pages) state.page = pages;
        if (state.page < 1) state.page = 1;
        var start = (state.page - 1) * pageSize;
        var end = Math.min(start + pageSize, total);

        rows.forEach(function (r) { r.style.display = 'none'; });
        filtered.forEach(function (r, idx) {
          r.style.display = (idx >= start && idx < end) ? '' : 'none';
        });

        if (rows.length === 0) {
          if (emptyRow) emptyRow.style.display = '';
          noResultRow.style.display = 'none';
        } else {
          if (emptyRow) emptyRow.style.display = 'none';
          if (total === 0) {
            if (!noResultRow.parentNode) tbody.appendChild(noResultRow);
            noResultRow.style.display = '';
          } else {
            noResultRow.style.display = 'none';
          }
        }

        var info = footer.querySelector('.pagination-info');
        info.textContent = total === 0
          ? 'Showing 0 of 0 records'
          : 'Showing ' + (start + 1) + '–' + end + ' of ' + total + ' record' + (total === 1 ? '' : 's');

        var pagesWrap = footer.querySelector('.pagination-pages');
        pagesWrap.innerHTML = '';

        var prev = document.createElement('button');
        prev.type = 'button';
        prev.className = 'pagination-btn';
        prev.setAttribute('aria-label', 'Previous page');
        prev.innerHTML = '<i class="fas fa-chevron-left"></i>';
        prev.disabled = state.page <= 1 || total === 0;
        prev.addEventListener('click', function () { state.page -= 1; render(); });
        pagesWrap.appendChild(prev);

        var btnPages = [];
        if (pages <= 7) {
          for (var i = 1; i <= pages; i++) btnPages.push(i);
        } else {
          var set = {};
          [1, 2, pages - 1, pages, state.page - 1, state.page, state.page + 1].forEach(function (n) {
            if (n >= 1 && n <= pages) set[n] = true;
          });
          var sorted = Object.keys(set).map(Number).sort(function (a, b) { return a - b; });
          for (var k = 0; k < sorted.length; k++) {
            if (k > 0 && sorted[k] - sorted[k - 1] > 1) btnPages.push('...');
            btnPages.push(sorted[k]);
          }
        }

        btnPages.forEach(function (p) {
          if (p === '...') {
            var span = document.createElement('span');
            span.className = 'pagination-info';
            span.style.padding = '0 0.25rem';
            span.textContent = '…';
            pagesWrap.appendChild(span);
          } else {
            var b = document.createElement('button');
            b.type = 'button';
            b.className = 'pagination-btn' + (p === state.page ? ' active' : '');
            b.textContent = p;
            if (p === state.page) b.setAttribute('aria-current', 'page');
            b.addEventListener('click', function () { state.page = p; render(); });
            pagesWrap.appendChild(b);
          }
        });

        var next = document.createElement('button');
        next.type = 'button';
        next.className = 'pagination-btn';
        next.setAttribute('aria-label', 'Next page');
        next.innerHTML = '<i class="fas fa-chevron-right"></i>';
        next.disabled = state.page >= pages || total === 0;
        next.addEventListener('click', function () { state.page += 1; render(); });
        pagesWrap.appendChild(next);
      }

      card.querySelectorAll('[data-table-search]').forEach(function (input) {
        input.addEventListener('input', function () {
          state.query = input.value || '';
          state.page = 1;
          render();
        });
      });

      card.querySelectorAll('[data-status-filter]').forEach(function (btn) {
        btn.addEventListener('click', function (e) {
          e.preventDefault();
          state.status = btn.getAttribute('data-status-filter') || 'all';
          state.page = 1;
          var group = btn.closest('.filter-pills') || card;
          group.querySelectorAll('[data-status-filter]').forEach(function (sib) {
            sib.classList.toggle('active', sib === btn);
          });
          render();
        });
      });

      card.querySelectorAll('th.sortable').forEach(function (th) {
        th.setAttribute('tabindex', '0');
        function sortByCol() {
          var index = Array.prototype.indexOf.call(th.parentNode.children, th);
          var asc = !th.classList.contains('asc');
          card.querySelectorAll('th.sortable').forEach(function (h) {
            h.classList.remove('asc', 'desc');
          });
          th.classList.add(asc ? 'asc' : 'desc');
          rows.sort(function (a, b) {
            var aText = ((a.children[index] || {}).textContent || '').trim();
            var bText = ((b.children[index] || {}).textContent || '').trim();
            var aNum = parseFloat(aText.replace(/[^0-9.-]/g, ''));
            var bNum = parseFloat(bText.replace(/[^0-9.-]/g, ''));
            var cmp;
            if (!isNaN(aNum) && !isNaN(bNum) && /[0-9]/.test(aText) && /[0-9]/.test(bText)) {
              cmp = aNum - bNum;
            } else {
              cmp = aText.localeCompare(bText);
            }
            return asc ? cmp : -cmp;
          });
          rows.forEach(function (r) { tbody.appendChild(r); });
          render();
        }
        th.addEventListener('click', sortByCol);
        th.addEventListener('keydown', function (e) {
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); sortByCol(); }
        });
      });

      card.addEventListener('ds-search', function (e) {
        state.query = e.detail || '';
        state.page = 1;
        render();
      });
      card.addEventListener('ds-filter', function (e) {
        state.status = e.detail || 'all';
        state.page = 1;
        render();
      });

      card._dsRender = render;
      card._dsGetFiltered = getFiltered;
      render();
    });

    /* External search / status controls targeting specific cards via data-table-target */
    document.querySelectorAll('[data-table-target]').forEach(function (control) {
      var card = document.querySelector(control.getAttribute('data-table-target'));
      if (!card) return;
      if (control.hasAttribute('data-table-search')) {
        control.addEventListener('input', function () {
          card.dispatchEvent(new CustomEvent('ds-search', { detail: control.value }));
        });
      }
      if (control.hasAttribute('data-status-filter')) {
        control.addEventListener('click', function (e) {
          e.preventDefault();
          var group = control.closest('.filter-pills') || document;
          group.querySelectorAll('[data-status-filter][data-table-target="' + control.getAttribute('data-table-target') + '"]').forEach(function (sib) {
            sib.classList.toggle('active', sib === control);
          });
          card.dispatchEvent(new CustomEvent('ds-filter', { detail: control.getAttribute('data-status-filter') }));
        });
      }
    });

    /* CSV export */
    document.querySelectorAll('[data-export-csv]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        var selector = btn.getAttribute('data-export-csv');
        var card = selector ? document.querySelector(selector) : btn.closest('.table-card');
        if (!card) card = document.querySelector('.table-card');
        if (!card) return;
        var table = card.querySelector('table');
        if (!table) return;

        var ths = Array.prototype.slice.call(table.querySelectorAll('thead th'));
        var keepIndices = [];
        ths.forEach(function (th, idx) {
          if (!th.classList.contains('no-export')) keepIndices.push(idx);
        });

        var lines = [];
        var headers = keepIndices.map(function (idx) {
          return csvEscape(ths[idx].textContent.replace(/\s+/g, ' ').trim());
        });
        if (headers.length) lines.push(headers.join(','));

        var bodyRows = card._dsGetFiltered
          ? card._dsGetFiltered()
          : Array.prototype.slice.call(table.querySelectorAll('tbody tr')).filter(function (r) {
              return !r.hasAttribute('data-empty-row') && r.style.display !== 'none';
            });
        bodyRows.forEach(function (row) {
          if (row.querySelector('td[colspan]') || row.children.length < ths.length) return;
          var cells = keepIndices.map(function (idx) {
            var td = row.children[idx];
            return csvEscape(td ? td.textContent.replace(/\s+/g, ' ').trim() : '');
          });
          lines.push(cells.join(','));
        });

        var filename = btn.getAttribute('data-export-name') || 'hospitalcare-export.csv';
        var blob = new Blob(['\uFEFF' + lines.join('\n')], { type: 'text/csv;charset=utf-8;' });
        var url = URL.createObjectURL(blob);
        var a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setTimeout(function () { URL.revokeObjectURL(url); }, 500);
      });
    });
  }

  function csvEscape(value) {
    var s = String(value == null ? '' : value);
    if (/[",\n]/.test(s)) s = '"' + s.replace(/"/g, '""') + '"';
    return s;
  }

  /* ---------------- Public Card Grid Search/Filter ---------------- */
  function initGridFilters() {
    var controllers = {};

    function getController(targetSelector) {
      if (!targetSelector || controllers[targetSelector]) return controllers[targetSelector];
      var target = document.querySelector(targetSelector);
      if (!target) return null;
      var filterCard = document.querySelector(targetSelector.replace(/-items$|-grid$/, '') + '-filters') ||
        document.querySelector('[data-grid-search="' + targetSelector + '"]') && document.querySelector('[data-grid-search="' + targetSelector + '"]').closest('.filter-card') ||
        target.parentElement;
      var countEl = (filterCard || document).querySelector('[data-filter-count]');
      var noResults = document.querySelector('[data-grid-empty]');
      var state = { query: '', chip: '' };
      var items = Array.prototype.slice.call(target.querySelectorAll('.filter-item'));

      function apply() {
        var q = (state.query || '').toLowerCase().trim();
        var chip = (state.chip || '').toLowerCase().trim();
        var visible = 0;
        items.forEach(function (item) {
          var itemSpec = (item.getAttribute('data-specialization') || '').toLowerCase();
          var matchQuery = !q || item.textContent.toLowerCase().indexOf(q) !== -1;
          var matchChip = !chip || (itemSpec ? itemSpec === chip : item.textContent.toLowerCase().indexOf(chip) !== -1);
          var match = matchQuery && matchChip;
          item.style.display = match ? '' : 'none';
          if (match) visible++;
        });
        if (countEl) countEl.textContent = visible;
        if (noResults) noResults.style.display = visible === 0 ? '' : 'none';
      }

      var controller = { state: state, apply: apply, input: null, chips: [] };
      controllers[targetSelector] = controller;
      return controller;
    }

    document.querySelectorAll('[data-grid-search]').forEach(function (input) {
      var targetSelector = input.getAttribute('data-grid-search');
      var controller = getController(targetSelector);
      if (!controller) return;
      controller.input = input;
      input.addEventListener('input', function () {
        controller.state.query = input.value || '';
        controller.apply();
      });
    });

    document.querySelectorAll('[data-grid-chip]').forEach(function (chip) {
      var targetSelector = chip.getAttribute('data-grid-target');
      if (!targetSelector) {
        var scope = chip.closest('.filter-card') || document;
        var input = scope.querySelector('[data-grid-search]');
        if (input) targetSelector = input.getAttribute('data-grid-search');
      }
      var controller = getController(targetSelector);
      if (!controller) return;
      if (controller.chips.indexOf(chip) === -1) controller.chips.push(chip);
      chip.addEventListener('click', function (e) {
        e.preventDefault();
        var value = chip.getAttribute('data-grid-chip') || '';
        controller.state.chip = controller.state.chip.toLowerCase() === value.toLowerCase() ? '' : value;
        controller.chips.forEach(function (c) {
          c.classList.toggle('active', controller.state.chip !== '' && (c.getAttribute('data-grid-chip') || '').toLowerCase() === controller.state.chip.toLowerCase());
          c.setAttribute('aria-pressed', c.classList.contains('active') ? 'true' : 'false');
        });
        controller.apply();
      });
    });

    document.querySelectorAll('[data-grid-reset]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        var targetSelector = btn.getAttribute('data-grid-reset');
        if (!targetSelector) {
          var scope = btn.closest('.filter-card') || document;
          var input = scope.querySelector('[data-grid-search]');
          if (input) targetSelector = input.getAttribute('data-grid-search');
        }
        var controller = controllers[targetSelector];
        if (!controller) return;
        controller.state.query = '';
        controller.state.chip = '';
        if (controller.input) controller.input.value = '';
        controller.chips.forEach(function (c) {
          c.classList.remove('active');
          c.setAttribute('aria-pressed', 'false');
        });
        controller.apply();
      });
    });
  }

  /* ---------------- Print Buttons ---------------- */
  function initPrintButtons() {
    document.querySelectorAll('[data-print]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        window.print();
      });
    });
  }

  /* ---------------- Booking Slot Chips ---------------- */
  function initSlotChips() {
    var chips = document.querySelectorAll('.slot-chip[data-slot-time]');
    if (!chips.length) return;

    var timeInput = document.querySelector('#id_appointment_time, input[name="appointment_time"]');
    var dateInput = document.querySelector('#id_appointment_date, input[name="appointment_date"]');
    var dayNames = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

    function formatLocalDate(d) {
      var y = d.getFullYear();
      var m = String(d.getMonth() + 1).padStart(2, '0');
      var day = String(d.getDate()).padStart(2, '0');
      return y + '-' + m + '-' + day;
    }

    function nextDateForDay(dayName) {
      var targetDow = dayNames.indexOf(dayName);
      if (targetDow < 0) return '';
      var now = new Date();
      now.setHours(0, 0, 0, 0);
      var diff = (targetDow - now.getDay() + 7) % 7;
      now.setDate(now.getDate() + diff);
      return formatLocalDate(now);
    }

    chips.forEach(function (chip) {
      chip.addEventListener('click', function (e) {
        e.preventDefault();
        chips.forEach(function (c) { c.classList.remove('selected'); });
        chip.classList.add('selected');
        var time = chip.getAttribute('data-slot-time');
        var day = chip.getAttribute('data-slot-day');
        if (timeInput && time) {
          timeInput.value = time;
          timeInput.dispatchEvent(new Event('change', { bubbles: true }));
        }
        if (dateInput && day) {
          var nextDate = nextDateForDay(day);
          if (nextDate) dateInput.value = nextDate;
          dateInput.dispatchEvent(new Event('change', { bubbles: true }));
        }
      });
    });

    if (dateInput) {
      dateInput.addEventListener('change', function () {
        if (!dateInput.value) return;
        var parts = dateInput.value.split('-').map(Number);
        var selected = new Date(parts[0], parts[1] - 1, parts[2]);
        var dayName = dayNames[selected.getDay()];
        chips.forEach(function (c) {
          if (c.getAttribute('data-slot-day') !== dayName) c.classList.remove('selected');
        });
      });
    }
  }

  /* ---------------- Login Role Tabs (informational, auth routes by user.role) ---------------- */
  function initRoleTabs() {
    var tabs = document.querySelectorAll('[data-role-tab]');
    if (!tabs.length) return;
    var note = document.querySelector('[data-role-note]');

    function activate(tab) {
      tabs.forEach(function (t) {
        t.classList.toggle('active', t === tab);
        t.setAttribute('aria-selected', t === tab ? 'true' : 'false');
      });
      if (note) {
        var desc = tab.getAttribute('data-role-desc');
        if (desc) note.textContent = desc;
      }
    }

    var params = new URLSearchParams(window.location.search);
    var initialRole = (params.get('role') || '').toLowerCase();
    if (initialRole) {
      tabs.forEach(function (t) {
        if ((t.getAttribute('data-role-tab') || '').toLowerCase() === initialRole) activate(t);
      });
    }

    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () { activate(tab); });
    });
  }

  /* ---------------- Registration Password Match Hint ---------------- */
  function initPasswordMatch() {
    document.querySelectorAll('[data-password-check]').forEach(function (form) {
      var p1 = form.querySelector('input[name="password1"]');
      var p2 = form.querySelector('input[name="password2"]');
      var hint = form.querySelector('[data-password-match]');
      if (!p1 || !p2 || !hint) return;
      hint.style.display = 'none';
      function check() {
        if (!p1.value || !p2.value) {
          hint.style.display = 'none';
          return;
        }
        hint.style.display = 'block';
        if (p1.value === p2.value) {
          hint.textContent = 'Passwords match';
          hint.style.color = 'var(--success)';
        } else {
          hint.textContent = 'Passwords do not match yet';
          hint.style.color = 'var(--danger)';
        }
      }
      p1.addEventListener('input', check);
      p2.addEventListener('input', check);
    });
  }

  /* ---------------- Submit Loading State ---------------- */
  function initSubmitLoading() {
    document.querySelectorAll('form[data-submit-loading]').forEach(function (form) {
      form.addEventListener('submit', function () {
        if (form.checkValidity && !form.checkValidity()) return;
        var btn = form.querySelector('button[type="submit"], .btn[type="submit"]');
        if (btn) btn.classList.add('is-loading');
      });
    });
  }
})();
