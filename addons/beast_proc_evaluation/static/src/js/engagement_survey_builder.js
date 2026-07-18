odoo.define('beast_proc_evaluation.engagement_survey_builder', function (require) {
"use strict";

var AbstractAction = require('web.AbstractAction');
var core = require('web.core');
var QWeb = core.qweb;
var _t = core._t;

/**
 * Bespoke drag-drop builder for vendor ENGAGEMENT surveys. Loads/saves the
 * native survey.survey questions through the server builder API
 * (beast_builder_load / beast_builder_save) — reuses Odoo's survey engine for
 * storage, portal rendering and response capture; this is only the authoring
 * UI (same client-action architecture as beast_proc_workflow_designer).
 */
var EngagementSurveyBuilder = AbstractAction.extend({
    hasControlPanel: false,
    events: {
        'click .o_esb_add': '_onAdd',
        'click .o_esb_del': '_onDel',
        'input .o_esb_title': '_onTitle',
        'input .o_esb_survey_title': '_onSurveyTitle',
        'input .o_esb_minpass': '_onMinPass',
        'change .o_esb_required': '_onRequired',
        'input .o_esb_answer': '_onAnswerEdit',
        'click .o_esb_add_answer': '_onAddAnswer',
        'click .o_esb_del_answer': '_onDelAnswer',
        'click .o_esb_save': '_onSave',
        'click .o_esb_reload': '_onReload',
        'click .o_esb_up': '_onUp',
        'click .o_esb_down': '_onDown',
        'dragstart .o_esb_card': '_onDragStart',
        'dragover .o_esb_card': '_onDragOver',
        'drop .o_esb_card': '_onDrop',
    },

    init: function (parent, action) {
        this._super.apply(this, arguments);
        var params = (action || {}).params || {};
        var ctx = (action || {}).context || {};
        this.surveyId = params.survey_id || ctx.builder_survey_id || false;
        this.state = null;
        this.dragIndex = null;
    },

    start: function () {
        var self = this;
        return this._super.apply(this, arguments).then(function () {
            return self._load();
        });
    },

    _load: function () {
        var self = this;
        if (!this.surveyId) {
            this.$el.html('<div class="alert alert-warning">' +
                _t('No engagement survey selected.') + '</div>');
            return Promise.resolve();
        }
        return this._rpc({
            model: 'survey.survey',
            method: 'beast_builder_load',
            args: [[this.surveyId]],
        }).then(function (data) {
            self.state = data;
            self._render();
        });
    },

    _render: function () {
        this.$el.html(QWeb.render(
            'beast_proc_evaluation.EngagementSurveyBuilder',
            {widget: this, state: this.state}));
    },

    _card: function (idx) { return this.state.questions[idx]; },

    // --- edits -------------------------------------------------------
    _onSurveyTitle: function (ev) {
        this.state.title = $(ev.currentTarget).val();
    },
    _onMinPass: function (ev) {
        this.state.min_pass = parseFloat($(ev.currentTarget).val()) || 0;
    },
    _onAdd: function (ev) {
        var kind = $(ev.currentTarget).data('kind');
        var choice = (kind === 'choice' || kind === 'multichoice');
        this.state.questions.push({
            id: false, kind: kind, title: '', required: false,
            answers: choice ? ['Option 1'] : [],
        });
        this._render();
    },
    _onDel: function (ev) {
        this.state.questions.splice($(ev.currentTarget).data('idx'), 1);
        this._render();
    },
    _onTitle: function (ev) {
        this._card($(ev.currentTarget).data('idx')).title =
            $(ev.currentTarget).val();
    },
    _onRequired: function (ev) {
        this._card($(ev.currentTarget).data('idx')).required =
            $(ev.currentTarget).is(':checked');
    },
    _onAnswerEdit: function (ev) {
        var i = $(ev.currentTarget).data('idx');
        var a = $(ev.currentTarget).data('aidx');
        this._card(i).answers[a] = $(ev.currentTarget).val();
    },
    _onAddAnswer: function (ev) {
        var card = this._card($(ev.currentTarget).data('idx'));
        card.answers = (card.answers || []).concat(
            ['Option ' + ((card.answers || []).length + 1)]);
        this._render();
    },
    _onDelAnswer: function (ev) {
        var i = $(ev.currentTarget).data('idx');
        var a = $(ev.currentTarget).data('aidx');
        this._card(i).answers.splice(a, 1);
        this._render();
    },

    // --- reorder -----------------------------------------------------
    _move: function (from, to) {
        if (to < 0 || to >= this.state.questions.length) { return; }
        var q = this.state.questions.splice(from, 1)[0];
        this.state.questions.splice(to, 0, q);
        this._render();
    },
    _onUp: function (ev) {
        var i = $(ev.currentTarget).data('idx'); this._move(i, i - 1);
    },
    _onDown: function (ev) {
        var i = $(ev.currentTarget).data('idx'); this._move(i, i + 1);
    },
    _onDragStart: function (ev) {
        this.dragIndex = $(ev.currentTarget).data('idx');
    },
    _onDragOver: function (ev) { ev.preventDefault(); },
    _onDrop: function (ev) {
        ev.preventDefault();
        var to = $(ev.currentTarget).data('idx');
        if (this.dragIndex !== null && this.dragIndex !== to) {
            this._move(this.dragIndex, to);
        }
        this.dragIndex = null;
    },

    // --- persistence -------------------------------------------------
    _onReload: function () { this._load(); },
    _onSave: function () {
        var self = this;
        return this._rpc({
            model: 'survey.survey',
            method: 'beast_builder_save',
            args: [[this.surveyId], this.state.title, this.state.questions,
                   this.state.min_pass],
        }).then(function (data) {
            self.state = data;
            self._render();
            if (self.displayNotification) {
                self.displayNotification({
                    title: _t('Saved'),
                    message: _t('Engagement survey saved.'),
                    type: 'success',
                });
            }
        });
    },
});

core.action_registry.add(
    'beast_engagement_survey_builder', EngagementSurveyBuilder);

return EngagementSurveyBuilder;
});
