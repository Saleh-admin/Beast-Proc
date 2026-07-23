odoo.define('beast_proc_workflow_designer.designer', function (require) {
"use strict";

var AbstractAction = require('web.AbstractAction');
var core = require('web.core');
var QWeb = core.qweb;
var _t = core._t;

var uidCounter = 0;

var WorkflowDesigner = AbstractAction.extend({
    hasControlPanel: false,
    events: {
        'change .o_wfd_selector': '_onSelectWorkflow',
        'click .o_wfd_new': '_onNewWorkflow',
        'click .o_wfd_duplicate': '_onDuplicate',
        'click .o_wfd_edit_wf': '_onEditWorkflow',
        'click .o_wfd_save': '_onSave',
        'click .o_wfd_reload': '_onReload',
        'click .o_wfd_route_chip': '_onSelectRoute',
        'click .o_wfd_add_route': '_onAddRoute',
        'click .o_wfd_del_route': '_onDeleteRoute',
        'click .o_wfd_stage_card': '_onSelectStage',
        'click .o_wfd_add_stage': '_onAddStage',
        'click .o_wfd_add_approval': '_onAddApproval',
        'click .o_wfd_del_stage': '_onDeleteStage',
        'click .o_wfd_move_left': '_onMoveLeft',
        'click .o_wfd_move_right': '_onMoveRight',
        'click .o_wfd_rule_chip': '_onSelectRule',
        'click .o_wfd_add_rule': '_onAddRule',
        'click .o_wfd_del_rule': '_onDeleteRule',
        'click .o_wfd_rule_up': '_onRuleUp',
        'click .o_wfd_rule_down': '_onRuleDown',
        'click .o_wfd_notif_chip': '_onSelectNotif',
        'click .o_wfd_add_notif': '_onAddNotif',
        'click .o_wfd_del_notif': '_onDeleteNotif',
        'change .o_wfd_editor [data-field]': '_onEditField',
    },

    init: function (parent, action) {
        this._super.apply(this, arguments);
        this.initialWorkflowId =
            ((action || {}).context || {}).designer_workflow_id || false;
        this.state = null;
    },

    start: function () {
        var self = this;
        return this._super.apply(this, arguments).then(function () {
            return self._load(self.initialWorkflowId);
        });
    },

    // ------------------------------------------------------------------
    // data
    // ------------------------------------------------------------------
    _load: function (workflowId) {
        var self = this;
        return this._rpc({
            model: 'beast.workflow.definition',
            method: 'designer_load',
            args: [workflowId || false],
        }).then(function (data) {
            self._applyLoad(data);
        });
    },

    _applyLoad: function (data) {
        this.state = {
            workflows: data.workflows,
            groups: data.groups,
            users: data.users,
            workflow: data.workflow || {
                id: false, code: '', name: '', model_name: '',
                entry_state: 'draft', exit_state: 'closed',
            },
            stages: (data.stages || []).map(function (s) {
                s._uid = ++uidCounter;
                return s;
            }),
            rules: (data.rules || []).map(function (r) {
                r._uid = ++uidCounter;
                return r;
            }),
            routes: (data.routes || []).map(function (r) {
                r._uid = ++uidCounter;
                return r;
            }),
            notifications: (data.notifications || []).map(function (n) {
                n._uid = ++uidCounter;
                return n;
            }),
            departments: data.departments || [],
            templates: data.templates || [],
            mailTemplates: data.mail_templates || [],
            hasRoutes: !!data.has_routes,
            hasTemplates: !!data.has_templates,
            deletedStageIds: [],
            deletedRuleIds: [],
            deletedRouteIds: [],
            deletedNotifIds: [],
            dirty: false,
            sel: {type: 'workflow'},
        };
        this._renderCanvas();
    },

    _payload: function () {
        var st = this.state;
        return {
            workflow_id: st.workflow.id,
            vals: {
                code: st.workflow.code, name: st.workflow.name,
                model_name: st.workflow.model_name,
                entry_state: st.workflow.entry_state,
                exit_state: st.workflow.exit_state,
            },
            stages: st.stages.map(function (s) {
                return {
                    id: s.id, code: (s.code || '').trim(), name: s.name,
                    owner_group_xmlid: s.owner_group_xmlid || false,
                    is_approval: !!s.is_approval,
                    protected: !!s.protected,
                    skippable: s.skippable === undefined ? true : !!s.skippable,
                    auto_advance: !!s.auto_advance,
                    sla_hours: parseFloat(s.sla_hours) || 0,
                    parallel_group: s.parallel_group || false,
                    description: s.description || false,
                };
            }),
            rules: st.rules.filter(function (r) { return !!r._touched || !r.id; })
                .map(function (r) {
                    return {
                        id: r.id, stage_code: r.stage_code,
                        sequence: parseInt(r.sequence, 10) || 10,
                        value_from: parseFloat(r.value_from) || 0,
                        value_to: parseFloat(r.value_to) || 0,
                        mode: r.mode || 'single',
                        quorum_count: parseInt(r.quorum_count, 10) || 0,
                        risk: r.risk || false,
                        context_applicability: r.context_applicability || 'both',
                        approver_group_id: r.approver_group_id || false,
                        approver_user_id: r.approver_user_id || false,
                    };
                }),
            routes: st.routes.map(function (r) {
                return {
                    id: r.id, name: r.name || false,
                    sequence: parseInt(r.sequence, 10) || 10,
                    context_type: r.context_type || false,
                    department_id: r.department_id || false,
                    required_doc_types: r.required_doc_types || false,
                    allow_dimension_override: !!r.allow_dimension_override,
                    active: r.active === undefined ? true : !!r.active,
                    notes: r.notes || false,
                    allowed_template_ids: (r.allowed_template_ids || [])
                        .map(function (v) { return parseInt(v, 10); }),
                };
            }),
            notifications: st.notifications.map(function (n) {
                return {
                    id: n.id, stage_code: n.stage_code,
                    channel: n.channel || 'both',
                    recipient_mode: n.recipient_mode || 'stage_owner',
                    role_group_id: n.role_group_id || false,
                    template_id: n.template_id || false,
                    active: n.active === undefined ? true : !!n.active,
                };
            }),
            deleted_stage_ids: st.deletedStageIds,
            deleted_rule_ids: st.deletedRuleIds,
            deleted_route_ids: st.deletedRouteIds,
            deleted_notif_ids: st.deletedNotifIds,
        };
    },

    // ------------------------------------------------------------------
    // rendering
    // ------------------------------------------------------------------
    _renderCanvas: function () {
        this.$el.html(QWeb.render('beast_wfd.Designer', {w: this}));
        var self = this;
        var $lane = this.$('.o_wfd_lane');
        if ($lane.sortable) {
            $lane.sortable({
                items: '.o_wfd_stage_card',
                handle: '.o_wfd_drag',
                axis: 'y',
                tolerance: 'pointer',
                placeholder: 'o_wfd_placeholder',
                update: function () { self._onSortUpdate(); },
            });
        }
    },

    // template helpers ---------------------------------------------------
    groupLabel: function (xmlid) {
        var g = this.state.groups.find(function (x) { return x.xmlid === xmlid; });
        return g ? g.name : xmlid;
    },
    stageRules: function (code) {
        if (!code) { return []; }
        return this.state.rules.filter(function (r) {
            return r.stage_code === code;
        }).sort(function (a, b) {
            return (a.sequence - b.sequence) || (a.value_to - b.value_to);
        });
    },
    ruleLabel: function (r) {
        var who = _t('anyone?');
        if (r.approver_user_id) {
            var u = this.state.users.find(function (x) { return x.id === r.approver_user_id; });
            who = u ? u.name : r.user_name || '?';
        } else if (r.approver_group_id) {
            var g = this.state.groups.find(function (x) { return x.id === r.approver_group_id; });
            who = g ? g.name : r.group_name || '?';
        }
        var band = this._fmtK(r.value_from) + '–' +
            (r.value_to ? this._fmtK(r.value_to) : '∞');
        return band + ' · ' + (r.mode || 'single') + ' · ' + who;
    },
    _fmtK: function (v) {
        v = parseFloat(v) || 0;
        if (v >= 1000000) { return (v / 1000000) + 'M'; }
        if (v >= 1000) { return (v / 1000) + 'k'; }
        return String(v);
    },
    isSelectedStage: function (st) {
        return this.state.sel.type === 'stage' && this.state.sel.uid === st._uid;
    },
    isSelectedRule: function (r) {
        return this.state.sel.type === 'rule' && this.state.sel.uid === r._uid;
    },
    selStage: function () {
        var uid = this.state.sel.uid;
        return this.state.stages.find(function (s) { return s._uid === uid; });
    },
    selRule: function () {
        var uid = this.state.sel.uid;
        return this.state.rules.find(function (r) { return r._uid === uid; });
    },
    selRoute: function () {
        var uid = this.state.sel.uid;
        return this.state.routes.find(function (r) { return r._uid === uid; });
    },
    isSelectedRoute: function (r) {
        return this.state.sel.type === 'route' && this.state.sel.uid === r._uid;
    },
    deptName: function (id) {
        var d = this.state.departments.find(function (x) { return x.id === id; });
        return d ? d.name : '';
    },
    routeLabel: function (r) {
        var ctx = r.context_type || _t('any context');
        var dep = r.department_id ? this.deptName(r.department_id) : _t('any dept');
        return ctx + ' · ' + dep;
    },
    templateName: function (id) {
        var t = this.state.templates.find(function (x) { return x.id === id; });
        return t ? (t.code ? t.code + ' — ' + t.name : t.name) : '';
    },
    stageNotifs: function (code) {
        if (!code) { return []; }
        return this.state.notifications.filter(function (n) {
            return n.stage_code === code;
        });
    },
    notifLabel: function (n) {
        var who = n.recipient_mode || 'stage_owner';
        if (n.recipient_mode === 'role' && n.role_group_id) {
            var g = this.state.groups.find(function (x) { return x.id === n.role_group_id; });
            who = g ? g.name : (n.role_group_name || 'role');
        }
        return (n.channel || 'both') + ' → ' + who;
    },
    selNotif: function () {
        var uid = this.state.sel.uid;
        return this.state.notifications.find(function (n) { return n._uid === uid; });
    },
    isSelectedNotif: function (n) {
        return this.state.sel.type === 'notif' && this.state.sel.uid === n._uid;
    },

    // ------------------------------------------------------------------
    // handlers
    // ------------------------------------------------------------------
    _onSelectWorkflow: function (ev) {
        var id = parseInt($(ev.currentTarget).val(), 10) || false;
        if (this.state.dirty &&
            !window.confirm(_t('Discard unsaved changes?'))) {
            this._renderCanvas();
            return;
        }
        this._load(id);
    },

    _onNewWorkflow: function () {
        if (this.state.dirty &&
            !window.confirm(_t('Discard unsaved changes?'))) {
            return;
        }
        this._load(false);
    },

    _onEditWorkflow: function () {
        this.state.sel = {type: 'workflow'};
        this._renderCanvas();
    },

    _onDuplicate: function () {
        var self = this;
        if (!this.state.workflow.id) {
            window.alert(_t('Save the workflow before duplicating it.'));
            return;
        }
        if (this.state.dirty &&
            !window.confirm(_t('Discard unsaved changes and duplicate the saved version?'))) {
            return;
        }
        return this._rpc({
            model: 'beast.workflow.definition',
            method: 'designer_duplicate',
            args: [this.state.workflow.id],
        }).then(function (data) {
            self._applyLoad(data);
            if (self.displayNotification) {
                self.displayNotification({
                    title: _t('Workflow duplicated'),
                    message: _t('A copy was created with a new code — edit and save it.'),
                    type: 'success',
                });
            }
        });
    },

    _onSelectRoute: function (ev) {
        ev.stopPropagation();
        var uid = parseInt($(ev.currentTarget).data('rtuid'), 10);
        this.state.sel = {type: 'route', uid: uid};
        this._renderCanvas();
    },

    _onAddRoute: function () {
        if (!this.state.hasRoutes) {
            window.alert(_t('Workflow routes require the Procurement (PR) module.'));
            return;
        }
        var r = {
            id: false, name: _t('New route'), sequence: 10,
            context_type: '', department_id: false,
            required_doc_types: '',
            allow_dimension_override: false, _uid: ++uidCounter,
        };
        this.state.routes.push(r);
        this.state.sel = {type: 'route', uid: r._uid};
        this.state.dirty = true;
        this._renderCanvas();
    },

    _onDeleteRoute: function (ev) {
        ev.stopPropagation();
        var uid = parseInt($(ev.currentTarget).closest('.o_wfd_route_chip').data('rtuid'), 10);
        var r = this.state.routes.find(function (x) { return x._uid === uid; });
        if (!r) { return; }
        if (!window.confirm(_t('Remove this workflow route?'))) { return; }
        if (r.id) { this.state.deletedRouteIds.push(r.id); }
        this.state.routes = this.state.routes.filter(function (x) { return x._uid !== uid; });
        if (this.isSelectedRoute(r)) { this.state.sel = {type: 'workflow'}; }
        this.state.dirty = true;
        this._renderCanvas();
    },

    _onSelectNotif: function (ev) {
        ev.stopPropagation();
        var uid = parseInt($(ev.currentTarget).data('ntuid'), 10);
        this.state.sel = {type: 'notif', uid: uid};
        this._renderCanvas();
    },

    _onAddNotif: function (ev) {
        ev.stopPropagation();
        var cardUid = parseInt($(ev.currentTarget).closest('.o_wfd_stage_card').data('uid'), 10);
        var st = this.state.stages.find(function (s) { return s._uid === cardUid; });
        if (!st || !st.code) {
            window.alert(_t('Give the stage a technical code first — notifications attach by stage code (WF-ENTER:<code>).'));
            return;
        }
        var n = {
            id: false, stage_code: st.code, channel: 'both',
            recipient_mode: 'stage_owner', role_group_id: false,
            template_id: false, active: true, _uid: ++uidCounter,
        };
        this.state.notifications.push(n);
        this.state.sel = {type: 'notif', uid: n._uid};
        this.state.dirty = true;
        this._renderCanvas();
    },

    _onDeleteNotif: function (ev) {
        ev.stopPropagation();
        var uid = parseInt($(ev.currentTarget).closest('.o_wfd_notif_chip').data('ntuid'), 10);
        var n = this.state.notifications.find(function (x) { return x._uid === uid; });
        if (!n) { return; }
        if (!window.confirm(_t('Remove this stage-entry notification?'))) { return; }
        if (n.id) { this.state.deletedNotifIds.push(n.id); }
        this.state.notifications = this.state.notifications.filter(function (x) { return x._uid !== uid; });
        if (this.isSelectedNotif(n)) { this.state.sel = {type: 'workflow'}; }
        this.state.dirty = true;
        this._renderCanvas();
    },

    _onReload: function () {
        if (this.state.dirty &&
            !window.confirm(_t('Discard unsaved changes?'))) {
            return;
        }
        this._load(this.state.workflow.id);
    },

    _onSave: function () {
        var self = this;
        return this._rpc({
            model: 'beast.workflow.definition',
            method: 'designer_save',
            args: [this._payload()],
        }).then(function (res) {
            if (self.displayNotification) {
                self.displayNotification({
                    title: _t('Workflow saved'),
                    message: _t('Stages and approver rules written to the live configuration.'),
                    type: 'success',
                });
            }
            return self._load(res.workflow_id);
        });
    },

    _onSelectStage: function (ev) {
        var uid = parseInt($(ev.currentTarget).data('uid'), 10);
        this.state.sel = {type: 'stage', uid: uid};
        this._renderCanvas();
    },

    _addStage: function (isApproval) {
        var st = {
            id: false, code: '', name: isApproval ? _t('New Approval') : _t('New Stage'),
            owner_group_xmlid: '', is_approval: isApproval, protected: false,
            skippable: true,
            auto_advance: false, sla_hours: 0, parallel_group: '',
            description: '', _uid: ++uidCounter,
        };
        this.state.stages.push(st);
        this.state.sel = {type: 'stage', uid: st._uid};
        this.state.dirty = true;
        this._renderCanvas();
    },
    _onAddStage: function () { this._addStage(false); },
    _onAddApproval: function () { this._addStage(true); },

    _onDeleteStage: function (ev) {
        ev.stopPropagation();
        var uid = parseInt($(ev.currentTarget).closest('.o_wfd_stage_card').data('uid'), 10);
        var st = this.state.stages.find(function (s) { return s._uid === uid; });
        if (!st) { return; }
        if (!window.confirm(_t('Remove this stage from the workflow? Its approver rules stay in the matrix (they are keyed by stage code) unless removed explicitly.'))) {
            return;
        }
        if (st.id) { this.state.deletedStageIds.push(st.id); }
        this.state.stages = this.state.stages.filter(function (s) { return s._uid !== uid; });
        this.state.sel = {type: 'workflow'};
        this.state.dirty = true;
        this._renderCanvas();
    },

    _moveStage: function (ev, delta) {
        ev.stopPropagation();
        var uid = parseInt($(ev.currentTarget).closest('.o_wfd_stage_card').data('uid'), 10);
        var idx = this.state.stages.findIndex(function (s) { return s._uid === uid; });
        var to = idx + delta;
        if (idx < 0 || to < 0 || to >= this.state.stages.length) { return; }
        var arr = this.state.stages;
        var tmp = arr[idx]; arr[idx] = arr[to]; arr[to] = tmp;
        this.state.dirty = true;
        this._renderCanvas();
    },
    _onMoveLeft: function (ev) { this._moveStage(ev, -1); },
    _onMoveRight: function (ev) { this._moveStage(ev, 1); },

    _onSortUpdate: function () {
        var order = [];
        this.$('.o_wfd_lane .o_wfd_stage_card').each(function () {
            order.push(parseInt($(this).data('uid'), 10));
        });
        this.state.stages.sort(function (a, b) {
            return order.indexOf(a._uid) - order.indexOf(b._uid);
        });
        this.state.dirty = true;
        this._renderCanvas();
    },

    _onSelectRule: function (ev) {
        ev.stopPropagation();
        var uid = parseInt($(ev.currentTarget).data('ruid'), 10);
        this.state.sel = {type: 'rule', uid: uid};
        this._renderCanvas();
    },

    _onAddRule: function (ev) {
        ev.stopPropagation();
        var cardUid = parseInt($(ev.currentTarget).closest('.o_wfd_stage_card').data('uid'), 10);
        var st = this.state.stages.find(function (s) { return s._uid === cardUid; });
        if (!st || !st.code) {
            window.alert(_t('Give the stage a technical code first — approver rules attach by stage code.'));
            return;
        }
        var r = {
            id: false, stage_code: st.code, sequence: 10,
            value_from: 0, value_to: 0, mode: 'single', quorum_count: 0,
            risk: '', context_applicability: 'both',
            approver_group_id: false, approver_user_id: false,
            group_name: '', user_name: '', _touched: true,
            _uid: ++uidCounter,
        };
        this.state.rules.push(r);
        this.state.sel = {type: 'rule', uid: r._uid};
        this.state.dirty = true;
        this._renderCanvas();
    },

    _onDeleteRule: function (ev) {
        ev.stopPropagation();
        var uid = parseInt($(ev.currentTarget).closest('.o_wfd_rule_chip').data('ruid'), 10);
        var r = this.state.rules.find(function (x) { return x._uid === uid; });
        if (!r) { return; }
        if (!window.confirm(_t('Remove this approver rule from the matrix?'))) {
            return;
        }
        if (r.id) { this.state.deletedRuleIds.push(r.id); }
        this.state.rules = this.state.rules.filter(function (x) { return x._uid !== uid; });
        if (this.isSelectedRule(r)) { this.state.sel = {type: 'workflow'}; }
        this.state.dirty = true;
        this._renderCanvas();
    },

    _moveRule: function (ev, delta) {
        ev.stopPropagation();
        var uid = parseInt($(ev.currentTarget)
            .closest('.o_wfd_rule_chip').data('ruid'), 10);
        var rule = this.state.rules.find(function (x) { return x._uid === uid; });
        if (!rule) { return; }
        var siblings = this.stageRules(rule.stage_code);
        var idx = siblings.findIndex(function (x) { return x._uid === uid; });
        var to = idx + delta;
        if (idx < 0 || to < 0 || to >= siblings.length) { return; }
        // normalise to distinct, spaced sequences in the current display order
        siblings.forEach(function (r, i) {
            var seq = (i + 1) * 10;
            if (r.sequence !== seq) { r.sequence = seq; r._touched = true; }
        });
        // swap the two adjacent rules' sequence numbers
        var tmp = siblings[idx].sequence;
        siblings[idx].sequence = siblings[to].sequence;
        siblings[to].sequence = tmp;
        siblings[idx]._touched = true;
        siblings[to]._touched = true;
        this.state.dirty = true;
        this._renderCanvas();
    },
    _onRuleUp: function (ev) { this._moveRule(ev, -1); },
    _onRuleDown: function (ev) { this._moveRule(ev, 1); },

    _onEditField: function (ev) {
        var $el = $(ev.currentTarget);
        var field = $el.data('field');
        var value;
        if ($el.is(':checkbox')) {
            value = $el.prop('checked');
        } else if (field === 'allowed_template_ids') {
            // multi-select → array of ids
            value = ($el.val() || []).map(function (v) {
                return parseInt(v, 10);
            });
        } else if ($el.is('select') &&
                   (field === 'approver_group_id' ||
                    field === 'approver_user_id' ||
                    field === 'department_id' ||
                    field === 'role_group_id' ||
                    field === 'template_id')) {
            value = parseInt($el.val(), 10) || false;
        } else {
            value = $el.val();
        }
        var sel = this.state.sel;
        var target;
        if (sel.type === 'workflow') {
            target = this.state.workflow;
        } else if (sel.type === 'stage') {
            target = this.selStage();
        } else if (sel.type === 'route') {
            target = this.selRoute();
        } else if (sel.type === 'notif') {
            target = this.selNotif();
        } else {
            target = this.selRule();
            if (target) { target._touched = true; }
        }
        if (!target) { return; }
        if (sel.type === 'stage' && field === 'code') {
            // keep the stage's approver chips AND notifications attached when
            // the code changes (both key by stage code)
            var oldCode = target.code;
            this.state.rules.forEach(function (r) {
                if (r.stage_code === oldCode) {
                    r.stage_code = value;
                    r._touched = true;
                }
            });
            this.state.notifications.forEach(function (n) {
                if (n.stage_code === oldCode) { n.stage_code = value; }
            });
        }
        target[field] = value;
        this.state.dirty = true;
        this._renderCanvas();
    },
});

core.action_registry.add('beast_workflow_designer', WorkflowDesigner);

return WorkflowDesigner;

});
