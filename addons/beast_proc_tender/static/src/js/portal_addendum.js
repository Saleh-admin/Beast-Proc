/* R10a — vendor addendum navigator behaviours (vanilla, no framework):
   1. conditional questions toggle live off their gate answer;
   2. "Add requirement" clones a blank row card with the next index.
   Server-side visibility/validation stays authoritative — this is
   presentation only. */
odoo.define('beast_proc_tender.portal_addendum', function (require) {
    'use strict';

    function refreshConditionals(root) {
        root.querySelectorAll('.o_beast_add_conditional').forEach(
            function (node) {
                var gate = root.querySelector(
                    '[name="q_' + node.dataset.gate + '"]');
                var expected = (node.dataset.answer || '')
                    .trim().toLowerCase();
                var value = gate
                    ? (gate.value || '').trim().toLowerCase() : '';
                var matched = (value === expected);
                var effect = node.dataset.effect || 'show';
                if (effect !== 'require') {
                    node.dataset.visible = matched ? '1' : '0';
                }
                if (effect !== 'show') {
                    var star = node.querySelector(
                        '.o_beast_add_req_star');
                    if (star) {
                        star.style.display = matched ? '' : 'none';
                    }
                }
            });
    }

    function nextIndex(container) {
        var max = -1;
        container.querySelectorAll('.o_beast_add_rowcard').forEach(
            function (card) {
                var idx = parseInt(card.dataset.rowIndex || '0', 10);
                if (idx > max) { max = idx; }
            });
        return max + 1;
    }

    function init() {
        var root = document.querySelector('.o_beast_addendum');
        if (!root) { return; }
        refreshConditionals(root);
        root.addEventListener('change', function (ev) {
            if (ev.target.matches('select, input')) {
                refreshConditionals(root);
            }
        });
        root.querySelectorAll('.o_beast_add_addrow').forEach(
            function (button) {
                button.addEventListener('click', function (ev) {
                    ev.preventDefault();
                    var container = document.getElementById(
                        button.dataset.container);
                    var template = container.querySelector(
                        '.o_beast_add_rowcard[data-template="1"]');
                    var clone = template.cloneNode(true);
                    var idx = nextIndex(container);
                    clone.dataset.rowIndex = idx;
                    clone.removeAttribute('data-template');
                    clone.querySelector('.o_beast_add_rowtitle')
                        .textContent = 'Requirement ' + (idx + 1);
                    clone.querySelectorAll('input, select').forEach(
                        function (field) {
                            field.value = '';
                            field.name = field.name.replace(
                                /_r\d+_/, '_r' + idx + '_');
                        });
                    container.insertBefore(clone, button);
                });
            });
    }

    // assets load after DOMContentLoaded on portal pages — init must
    // not wait for an event that already fired
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    return {};
});
