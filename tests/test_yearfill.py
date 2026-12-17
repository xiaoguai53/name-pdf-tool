# -*- coding: utf-8 -*-
"""Year-fill rules. Real PDFs under Desktop/新 are optional checks."""

import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from yearfill import (
    extract_publication_year,
    filename_has_year,
    fill_missing_years,
    pick_year,
    propose_new_name,
)

DESKTOP = r"C:\Users\HK\Desktop\新"
WEI = "空冷型质子交换膜燃料电池堆温湿度特性自适应模糊建模与输出控制_卫东 2010.pdf"
CHU = "空冷型质子交换膜燃料电池电堆温度控制系统设计_褚磊民 2009.pdf"
LIU = "C 质子交换膜燃料电池中微纳输运过程的数值研究进展_刘丽娜 XJ 综述 2022.pdf"


class PickYearTests(unittest.TestCase):
    def test_wei_masthead_is_2010(self):
        text = (
            "第30卷 第23期 中国电机工程学报 Vol.30 No.23 Aug.15, 2010\n"
            "114 2010年8月15日 Proceedings of the CSEE ©2010\n"
            "文章编号：0258-8013 (2010) 23-0114-07\n"
        )
        choice = pick_year([text])
        self.assertEqual(choice.year, 2010)

    def test_chu_year_is_on_the_second_page(self):
        page0 = "空冷型质子交换膜燃料电池电堆温度控制系统设计\n褚磊民 卫东\n"
        page1 = "《工业控制计算机》2009年22卷第10期\n与风扇控制器采集得到的电堆实际工作温度值进行比较\n"
        choice = pick_year([page0, page1])
        self.assertEqual(choice.year, 2009)

    def test_formal_issue_beats_received_and_online_date(self):
        text = (
            "2022 年 第 67卷 第19 期: 2258~ 2276\n"
            "2021-01-31收稿,2021-05-28修回,2021-06-04接受,2021-06-07网络版发表\n"
            "引用格式: 科学通报,2022,67:2258–2276\n"
            "(in Chinese). ChinSciBull,2022,67:2258–2276, doi:10.1360/TB-2021-0133\n"
            "© 2021《中国科学》杂志社\n"
        )
        choice = pick_year([text])
        self.assertEqual(choice.year, 2022)

    def test_article_number_beats_doi_received_year(self):
        text = (
            "第 卷 第 期\n46 2 Vol. 46 No. 2\n年 月\n2025 2 Feb. 2025\n"
            "DOI：10.19912/j.0254-0096.tynxb.2023-1620 "
            "文章编号：0254-0096（2025）02-0156-09\n"
            "收稿日期：2023-10-07\n"
            "通信作者：张典（1983—）\n"
        )
        choice = pick_year([text])
        self.assertEqual(choice.year, 2025)

    def test_citation_year_beats_doi_stamp(self):
        text = (
            "研究 科技导报 2025，43（3）\n"
            "收稿日期：2024-07-29；修回日期：2024-09-09\n"
            "引用格式：赵小军,王智虎,陈敏学,等.空冷型氢燃料电池系统优化与控制策略研究[J]."
            "科技导报,2025,43(3):95-104;doi:10.3981/j.issn.1000-7857.2024.07.00925\n"
        )
        choice = pick_year([text])
        self.assertEqual(choice.year, 2025)

    def test_footer_issue_and_published_line(self):
        padding = "正文 " * 800
        magazine = padding + "\n新材料产业 NO.05 2018 9\n"
        self.assertEqual(pick_year(["封面没有年份", magazine]).year, 2018)
        article = (
            "Received:22October2025\nRevised:10November2025\nAccepted:19November2025\n"
            "Published:26November2025\n"
            + padding
        )
        self.assertEqual(pick_year([article]).year, 2025)

    def test_cite_this_and_acta_header(self):
        cite = "CiteThis:ACSAppl.Mater.Interfaces2024,16,34947−34961\n"
        self.assertEqual(pick_year([cite]).year, 2024)
        acta = "Acta Phys. -Chim. Sin. 2021, 37 (9), 2009095 (1 of 16)\n"
        self.assertEqual(pick_year([acta]).year, 2021)

    def test_cnki_doi_issue_year(self):
        text = "DOI: 10.3969/j.issn.1000-6826.2021.11.1501\n一种燃料电池双极板用钛带材的加工工艺研究\n"
        choice = pick_year([text])
        self.assertEqual(choice.year, 2021)

    def test_equal_scores_are_left_unchanged(self):
        text = "《学报》2010年1期\n《学报》2011年2期\n"
        choice = pick_year([text])
        self.assertIsNone(choice.year)

    def test_received_date_alone_is_not_a_year(self):
        choice = pick_year(["收稿日期：2023-10-07\n收稿日期：2023年10月7日\n"])
        self.assertIsNone(choice.year)

    def test_blank_scan_is_not_a_year(self):
        choice = pick_year(["", "  "])
        self.assertIsNone(choice.year)
        self.assertIn("文字", choice.reason)


class NameTests(unittest.TestCase):
    def test_append_year_and_strip_trailing_space(self):
        self.assertEqual(
            propose_new_name("空冷型质子交换膜燃料电池堆温湿度特性自适应模糊建模与输出控制_卫东.pdf", 2010),
            "空冷型质子交换膜燃料电池堆温湿度特性自适应模糊建模与输出控制_卫东 2010.pdf",
        )
        self.assertEqual(propose_new_name("李佳佳 .pdf", 2018), "李佳佳 2018.pdf")

    def test_placeholder_is_replaced(self):
        self.assertEqual(
            propose_new_name("C 实验 燃料电池发展与应用 20XX.pdf", 2018),
            "C 实验 燃料电池发展与应用 2018.pdf",
        )

    def test_year_token_ignores_publisher_ids(self):
        self.assertFalse(filename_has_year("1-s2.0-S0306261920317396-main.pdf"))
        self.assertFalse(filename_has_year("s41560-024-01536-4.pdf"))
        self.assertFalse(filename_has_year("C 实验 燃料电池发展与应用 20XX.pdf"))
        self.assertTrue(filename_has_year("空冷型质子交换膜燃料电池堆温湿度特性自适应模糊建模与输出控制_卫东 2010.pdf"))


class RealPdfTests(unittest.TestCase):
    def test_wei_and_chu_files(self):
        samples = {
            WEI: 2010,
            CHU: 2009,
            LIU: 2022,
        }
        for name, year in samples.items():
            path = os.path.join(DESKTOP, name)
            if not os.path.exists(path):
                self.skipTest(f"missing {name}")
            choice = extract_publication_year(path)
            self.assertEqual(choice.year, year, msg=f"{name}: {choice.reason}")

    def test_fill_uses_a_copy_and_does_not_touch_the_library(self):
        source = os.path.join(DESKTOP, WEI)
        chu = os.path.join(DESKTOP, CHU)
        if not os.path.exists(source) or not os.path.exists(chu):
            self.skipTest("sample PDFs are not on this machine")
        library_mtime = os.path.getmtime(source)
        with tempfile.TemporaryDirectory() as folder:
            old_wei = "空冷型质子交换膜燃料电池堆温湿度特性自适应模糊建模与输出控制_卫东.pdf"
            old_chu = "空冷型质子交换膜燃料电池电堆温度控制系统设计_褚磊民.pdf"
            shutil.copy(source, os.path.join(folder, old_wei))
            shutil.copy(chu, os.path.join(folder, old_chu))
            os.makedirs(os.path.join(folder, "子文件夹"))
            shutil.copy(source, os.path.join(folder, "子文件夹", old_wei))

            preview = fill_missing_years(folder, dry_run=True)
            self.assertTrue(os.path.exists(os.path.join(folder, old_wei)))
            self.assertEqual(len(preview.renamed), 2)

            done = fill_missing_years(folder, dry_run=False)
            self.assertEqual(
                sorted(new for _, new, _ in done.renamed),
                sorted([
                    "空冷型质子交换膜燃料电池堆温湿度特性自适应模糊建模与输出控制_卫东 2010.pdf",
                    "空冷型质子交换膜燃料电池电堆温度控制系统设计_褚磊民 2009.pdf",
                ]),
            )
            self.assertFalse(os.path.exists(os.path.join(folder, old_wei)))
            self.assertTrue(os.path.exists(os.path.join(folder, "子文件夹", old_wei)))
            again = fill_missing_years(folder, dry_run=False)
            self.assertEqual(again.renamed, [])
        self.assertEqual(os.path.getmtime(source), library_mtime)


if __name__ == "__main__":
    unittest.main()
