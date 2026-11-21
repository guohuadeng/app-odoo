/** @odoo-module **/

import { WebClient } from "@web/webclient/webclient";
import { TitlePlugin } from "@web/core/browser/title_plugin";
import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";
import { session } from "@web/session";

// 标题拼接顺序：操作名（action）在前，系统名（zopenerp）在后
// 核心是按 parts 插入顺序 join(" - ")，这里在每次设置后重排，把 zopenerp 移到最后
patch(TitlePlugin.prototype, {
    setParts(parts) {
        super.setParts(parts);
        const titleParts = this.titleParts();
        const keys = Object.keys(titleParts);
        const orderedKeys = [
            ...keys.filter((key) => key === "action"),
            ...keys.filter((key) => key !== "action" && key !== "zopenerp"),
            ...keys.filter((key) => key === "zopenerp"),
        ];
        if (keys.join("\u0000") === orderedKeys.join("\u0000")) {
            return;
        }
        // 删除后按目标顺序重新写入：已有键直接赋值不会改变位置
        const values = { ...titleParts };
        for (const key of keys) {
            delete titleParts[key];
        }
        for (const key of orderedKeys) {
            titleParts[key] = values[key];
        }
    },
});

patch(WebClient.prototype, {
    setup() {
        // 处理 navbar 全局可配置位置
        super.setup();
        const ui = useService("ui");
        this.state.navbar_pos_pc = session.app_navbar_pos_pc || 'top';
        this.state.navbar_pos_mobile = session.app_navbar_pos_mobile || 'top';
        if (ui.isSmall)
            this.state.navbar_pos = this.state.navbar_pos_mobile;
        else
            this.state.navbar_pos = this.state.navbar_pos_pc;
        if (this.state.navbar_pos === 'bottom') {
            document.body.className += ' navbar_pos_bottom';
        }

        const app_system_name = session.app_system_name || 'odooAi';
        // zopenerp is easy to grep
        this.title.setParts({ zopenerp: app_system_name });

    }
});
