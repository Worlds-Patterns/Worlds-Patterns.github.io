"""给本站自带的 CSS/JS 链接加上内容哈希（?v=…），部署后浏览器不会拿旧缓存配新页面。"""
import hashlib
import os
import re

ASSETS = ["assets/extra.css", "assets/katex.js", "assets/js/figures.js", "assets/js/play.js",
          "assets/js/script-toggle.js", "assets/js/journey.js", "assets/js/bazi.js", "assets/js/jiangyi.js",
          "assets/js/cards.js", "assets/js/kb.js", "assets/js/terminology.js"]
_versions = {}


def on_config(config):
    _versions.clear()
    for rel in ASSETS:
        path = os.path.join(config["docs_dir"], rel)
        if os.path.exists(path):
            with open(path, "rb") as f:
                _versions[rel] = hashlib.sha1(f.read()).hexdigest()[:8]
    return config


def on_post_page(output, page, config):
    for rel, v in _versions.items():
        output = re.sub(r'(["\'/])' + re.escape(rel) + r'(["\'])', r"\g<1>" + rel + "?v=" + v + r"\g<2>", output)
    return output
