/** @odoo-module **/

import { WebClient } from "@web/webclient/webclient";
import { patch } from "@web/core/utils/patch";
import { session } from "@web/session";

patch(WebClient.prototype, {
    setup() {
        // 处理 navbar 全局可配置位置
        var self = this;
        super.setup();
        this.state.navbar_pos_pc = session.app_navbar_pos_pc || 'top';
        this.state.navbar_pos_mobile = session.app_navbar_pos_mobile || 'top';
        if (self.env.isSmall)
            this.state.navbar_pos = this.state.navbar_pos_mobile;
        else
            this.state.navbar_pos = this.state.navbar_pos_pc;
        if (this.state.navbar_pos === 'bottom') {
            document.body.className += ' navbar_pos_bottom';
        }

        const app_system_name = session.app_system_name || 'odooAi';
        // zopenerp is easy to grep
        this.title.setParts({ zopenerp: app_system_name });

        // 标题拼接顺序：操作名（action）在前，系统名（zopenerp）在后
        // 核心是按 parts 插入顺序 join(" - ")，这里包一层 setParts 做重排
        var title = this.title;
        var originalSetParts = title.setParts.bind(title);
        title.setParts = function (parts) {
            var merged = Object.assign({}, title.getParts(), parts);
            var keys = Object.keys(merged).filter(function (key) { return merged[key]; });
            var orderedKeys = [
                ...keys.filter(function (key) { return key === "action"; }),
                ...keys.filter(function (key) { return key !== "action" && key !== "zopenerp"; }),
                ...keys.filter(function (key) { return key === "zopenerp"; }),
            ];
            // 先清空再按目标顺序重设：已有键直接赋值不会改变位置
            originalSetParts(Object.fromEntries(keys.map(function (key) { return [key, null]; })));
            originalSetParts(Object.fromEntries(orderedKeys.map(function (key) { return [key, merged[key]]; })));
        };
    }
});
