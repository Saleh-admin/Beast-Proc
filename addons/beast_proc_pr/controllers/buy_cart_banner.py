# -*- coding: utf-8 -*-
"""The PERSISTENT cart summary banner (corrective handoff §6.1) rendered
on top of the catalogue-first browse kanban (`banner_route`): cart count
+ total, Checkout, and the prominent "Can't find an item?" entry."""
from odoo import http, _
from odoo.http import request


class BuyCartBanner(http.Controller):

    @http.route('/beast_proc_pr/buy_cart_banner', auth='user', type='json')
    def buy_cart_banner(self):
        env = request.env
        cart = env['beast.buy.cart.line'].my_cart()
        total = sum(l.quantity * (l.price_estimate or 0.0) for l in cart)
        currency = env.company.currency_id
        action = env.ref('beast_proc_pr.action_beast_buy_checkout')
        checkout_href = '/web#action=%d' % action.id
        if cart:
            summary = _('%d line(s) in your cart — estimated %s %s.') % (
                len(cart), currency.symbol or currency.name,
                '{:,.2f}'.format(total))
        else:
            summary = _('Your cart is empty — add items from the cards '
                        'below.')
        html = (
            '<div class="alert alert-info d-flex align-items-center" '
            'style="margin:0;border-radius:0;justify-content:'
            'space-between;">'
            '<div><i class="fa fa-shopping-cart" style="margin-right:8px;"/>'
            '<b>%(title)s</b> %(summary)s</div>'
            '<div>'
            '<a class="btn btn-primary btn-sm" href="%(checkout)s" '
            'style="margin-right:6px;">%(checkout_label)s</a>'
            '<a class="btn btn-secondary btn-sm" href="%(checkout)s">'
            '%(cant_find)s</a>'
            '</div></div>'
        ) % {
            'title': _('Buy Something.'),
            'summary': summary,
            'checkout': checkout_href,
            'checkout_label': (_('Checkout (%d)') % len(cart)) if cart
            else _('Open Cart'),
            'cant_find': _("Can't find an item?"),
        }
        return {'html': html}
