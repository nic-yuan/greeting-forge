# -*- coding: utf-8 -*-
"""用两个不同领域的样本跑规则引擎，检查通用性（不能只对生鲜好使）。"""
import asyncio
import pathlib

from playwright.async_api import async_playwright

ROOT = pathlib.Path(r"C:\Work\Projects\greeting-forge")
OUT = ROOT / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
URL = (ROOT / "docs" / "index.html").as_uri()

CV = """林晓（示例）　商业管理 / 运营管理
10年+本地生活运营与供应链管理经验（示例文本）。
创始人 · 某餐饮供应链服务商 2022.01-2025.12
负责区域供应链运营与商户服务；搭建标准化采购与履约流程。
自建区域配送体系，持续优化履约成本。
创始人 · 某社区团购项目 2019.01-2022.12
负责私域社群、自提点与分拣履约。
负责人 · AI 产品探索 2026.01-至今
独立开发多种 AI 小工具，关注效率与合规。
投资经理 · 某投资机构 2016.02-2018.12
负责行业研究、尽职调查与交易结构设计。"""

CASES = [
    ("生鲜品类采购经理", """岗位名称：生鲜品类采购经理
岗位职责：
1. 负责生鲜品类采购计划制定与执行，保障供应稳定性；
2. 搭建并优化供应商评估与准入体系，控制采购成本；
3. 监控库存周转与损耗，输出品类经营分析报告；
任职要求：
1. 3年以上生鲜或快消品类采购经验；
2. 熟悉供应链全链路，具备成本与损耗管控能力；
3. 熟练使用数据分析工具，能独立输出报表。"""),
    ("AI 产品运营", """岗位名称：AI产品运营
岗位职责：
1. 负责AI智能体产品的用户增长与留存，制定拉新策略；
2. 搭建社群运营体系，提升用户活跃与复购；
3. 通过数据分析驱动产品迭代，输出指标看板；
4. 沉淀SOP，支撑规模化运营。
任职要求：
1. 2年以上运营经验，有AI或工具类产品经验优先；
2. 熟悉短视频/小红书内容运营，能独立策划活动；
3. 具备数据分析能力，熟练使用SQL或BI工具；
4. 有0到1搭建经验者优先。"""),
]


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome", headless=True)
        errs = []
        for i, (name, jd) in enumerate(CASES, 1):
            pg = await b.new_page(viewport={"width": 1440, "height": 1000})
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(URL, wait_until="load")
            await pg.fill("#cv", CV)
            await pg.fill("#jd", jd)
            await pg.click("#genBtn")
            await pg.wait_for_selector(".card", timeout=15000)
            await pg.wait_for_timeout(600)
            print("\n" + "=" * 68)
            print("样本 %d：%s" % (i, name))
            print("诊断:", await pg.inner_text("#diag"))
            for c in await pg.locator(".card").all():
                nm = await c.locator(".name").inner_text()
                tx = await c.locator(".text").inner_text()
                ln = await c.locator(".len").inner_text()
                print("\n  [%s] %s" % (nm, ln))
                print("  " + tx)
            if i == 1:
                await pg.screenshot(path=str(OUT / "02-result.png"))
                await pg.click("#themeBtn")
                await pg.wait_for_timeout(500)
                await pg.screenshot(path=str(OUT / "03-dark.png"))
            await pg.close()

        # 首屏 + 移动端
        pg = await b.new_page(viewport={"width": 1440, "height": 1000})
        await pg.goto(URL, wait_until="load")
        await pg.wait_for_timeout(700)
        await pg.screenshot(path=str(OUT / "01-input.png"))
        await pg.close()
        m = await b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        await m.goto(URL, wait_until="load")
        await m.fill("#cv", CV)
        await m.fill("#jd", CASES[0][1])
        await m.click("#genBtn")
        await m.wait_for_selector(".card")
        await m.wait_for_timeout(600)
        await m.screenshot(path=str(OUT / "04-mobile.png"))
        await m.close()
        await b.close()
        print("\nconsole errors:", errs or "无")


asyncio.run(main())
