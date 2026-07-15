odoo.define('beast_proc_theme.beast_error_dialog', function (require) {
'use strict';

// BeastProcError is a UserError subclass server-side, but the web client
// maps exception -> dialog by the exception's full CLASS PATH: unmapped
// classes fall back to the traceback "Odoo Server Error" dialog. Register
// the BEAST standard error so blocking validations render as the friendly
// warning popup they are.
var core = require('web.core');
var CrashManager = require('web.CrashManager').CrashManager;
var _lt = core._lt;

CrashManager.include({
    init: function () {
        this._super.apply(this, arguments);
        this.odooExceptionTitleMap[
            'odoo.addons.beast_proc_core.models.beast_error_code.BeastProcError'
        ] = _lt("BEAST PROC");
    },
});
});
