# -*- coding: utf-8 -*-

import json
from odoo import api, models, fields, _
from odoo.http import request
from odoo.tools.safe_eval import safe_eval


class BlogPost(models.Model):
    _inherit = 'blog.post'

    # 不允许暴力删除
    blog_id = fields.Many2one('blog.blog', ondelete='restrict')

    def write(self, vals):
        # cron 等无 HTTP 请求上下文时 request 未绑定，跳过网站相关同步逻辑
        try:
            # v20：website.get_current_website() 已删除，改为 env.website
            # （只认 context['website_id']，见 plan.md §A「env['website'].get_current_website()」条）
            website = request.env.website
        except (RuntimeError, AttributeError):
            return super(BlogPost, self).write(vals)
        if 'website_meta_og_img' in vals and not vals.get('cover_properties'):
            sync_blog_meta_background_img = self.env['ir.config_parameter'].sudo().get_str('app_website_blog_editor.sync_blog_meta_background_img')
            if sync_blog_meta_background_img:
                web_base_url = self.env['ir.config_parameter'].sudo().get_str('web.base.url', default='')
                for rec in self:
                    if not vals.get('website_meta_og_img') and website.has_social_default_image and website.social_default_image:
                        # 设置为空值则用 社媒seo图
                        img_url = website.image_url(website, 'social_default_image')
                    else:
                        # 后台表单保存时 env.website 可能为空记录集，domain 为 False
                        img_url = (vals.get('website_meta_og_img') or '').replace(web_base_url, '').replace(website.domain or '', '')
                    if img_url:
                        cover_properties = json.loads(rec.cover_properties)
                        cover_properties.update({
                            'background-image': 'url("%s")' % img_url,
                        })
                        vals.update({
                            'cover_properties': json.dumps(cover_properties)
                        })
        return super(BlogPost, self).write(vals)

    def action_post_debug_view(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id('website_blog.action_blog_post')

        action['views'] = [(self.env.ref('website_blog.view_blog_post_form').id, 'form')]
        action['res_id'] = self.id
        return action

    def action_post_code_view(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id('website_blog.action_blog_post')

        action['views'] = [(self.env.ref('app_website_blog_editor.app_blog_post_form_view_code').id, 'form')]
        action['res_id'] = self.id
        return action
