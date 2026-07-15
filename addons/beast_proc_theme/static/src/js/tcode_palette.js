odoo.define('beast_proc_theme.tcode_palette', function (require) {
"use strict";

/**
 * BEAST PROC T-code command palette (D6).
 *
 * A systray quick-navigation input: type a T-code (e.g. ZPR01) and press
 * Enter to jump to its screen. Resolution and group-gating happen server-side
 * in beast.tcode.resolve_code — the palette is transport only, so access
 * control can never be bypassed from the client.
 */
var SystrayMenu = require('web.SystrayMenu');
var Widget = require('web.Widget');
var core = require('web.core');
var _t = core._t;

var TCodePalette = Widget.extend({
    template: 'beast_proc_theme.TCodePalette',
    events: {
        'keydown .o_beast_tcode_input': '_onKeydown',
        'click .o_beast_tcode_toggle': '_onToggle',
    },

    _onToggle: function (ev) {
        ev.preventDefault();
        this.$('.o_beast_tcode_box').toggleClass('o_hidden');
        this.$('.o_beast_tcode_input').val('').focus();
    },

    _onKeydown: function (ev) {
        if (ev.key === 'Escape') {
            this.$('.o_beast_tcode_box').addClass('o_hidden');
            return;
        }
        if (ev.key !== 'Enter') {
            return;
        }
        var self = this;
        var $input = this.$('.o_beast_tcode_input');
        var code = ($input.val() || '').trim().toUpperCase();
        if (!code) {
            return;
        }
        this._rpc({
            model: 'beast.tcode',
            method: 'resolve_code',
            args: [code],
        }).then(function (result) {
            $input.val('');
            if (result.error) {
                self.displayNotification({
                    type: 'warning',
                    title: _t('BEAST PROC'),
                    message: result.error,
                });
            } else {
                self.$('.o_beast_tcode_box').addClass('o_hidden');
                self.do_action(result.action);
            }
        });
    },
});

SystrayMenu.Items.push(TCodePalette);

return TCodePalette;
});
