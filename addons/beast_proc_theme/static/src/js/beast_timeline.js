odoo.define('beast_proc_theme.beast_timeline', function (require) {
"use strict";

/**
 * YOU ARE HERE NOW vertical timeline widget (Ticket §7.1 invariant, D6).
 *
 * Field widget rendering the timeline projection computed server-side on
 * beast.transaction.mixin (beast_timeline_json). Usage on transaction forms:
 *     <field name="beast_timeline_json" widget="beast_timeline" nolabel="1"/>
 */
var AbstractField = require('web.AbstractField');
var fieldRegistry = require('web.field_registry');
var core = require('web.core');
var _t = core._t;

var STATUS_LABELS = {
    completed: _t('Completed'),
    current: _t('YOU ARE HERE NOW'),
    pending: _t('Pending'),
    blocked: _t('Blocked'),
    returned: _t('Returned'),
    rejected: _t('Rejected'),
    skipped_fast_track: _t('Skipped — Fast Track'),
};

var BeastTimeline = AbstractField.extend({
    className: 'o_beast_timeline',
    supportedFieldTypes: ['text', 'char'],

    _render: function () {
        this.$el.empty();
        var stages = [];
        try {
            stages = JSON.parse(this.value || '[]');
        } catch (e) {
            stages = [];
        }
        if (!stages.length) {
            this.$el.append($('<div/>', {
                class: 'o_beast_timeline_empty text-muted',
                text: _t('Timeline starts at submission.'),
            }));
            return;
        }
        var $list = $('<ul/>', {class: 'o_beast_timeline_list'});
        stages.forEach(function (stage) {
            var $item = $('<li/>', {
                class: 'o_beast_timeline_item o_beast_tl_' + stage.status,
            });
            var $marker = $('<span/>', {class: 'o_beast_tl_marker'});
            var $body = $('<span/>', {class: 'o_beast_tl_body'});
            $body.append($('<span/>', {class: 'o_beast_tl_stage', text: stage.stage}));
            $body.append($('<span/>', {
                class: 'o_beast_tl_status' + (stage.is_here ? ' o_beast_tl_here' : ''),
                text: STATUS_LABELS[stage.status] || stage.status,
            }));
            if (stage.protected) {
                $body.append($('<i/>', {
                    class: 'fa fa-shield o_beast_tl_protected',
                    title: _t('Protected stage — cannot be skipped, even by Fast Track'),
                }));
            }
            // cycle-time chip: elapsed in the stage, red when over SLA
            if (stage.elapsed_hours) {
                var elapsed = stage.elapsed_hours >= 24
                    ? (stage.elapsed_hours / 24).toFixed(1) + _t('d')
                    : stage.elapsed_hours.toFixed(1) + _t('h');
                $body.append($('<span/>', {
                    class: 'o_beast_tl_cycle' + (stage.over_sla ? ' o_beast_tl_over_sla' : ''),
                    text: elapsed + (stage.over_sla ? ' ⚠' : ''),
                    title: stage.over_sla
                        ? _t('Stage exceeded its SLA deadline')
                        : _t('Time spent in this stage'),
                }));
            }
            var meta = [];
            if (stage.user) { meta.push(stage.user); }
            if (stage.at) { meta.push(stage.at); }
            if (stage.sla_deadline) { meta.push(_t('SLA: ') + stage.sla_deadline); }
            if (meta.length) {
                $body.append($('<span/>', {class: 'o_beast_tl_meta', text: meta.join(' · ')}));
            }
            if (stage.note) {
                $body.append($('<span/>', {class: 'o_beast_tl_note', text: stage.note}));
            }
            $item.append($marker).append($body);
            $list.append($item);
        });
        this.$el.append($list);
    },
});

fieldRegistry.add('beast_timeline', BeastTimeline);

return BeastTimeline;
});
