"""Checks the built page against the trip data. Run: python3 test_build.py"""
import re
import runpy
import shutil
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class BuiltPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # build.py writes index.html next to itself, so build a copy of it
        with tempfile.TemporaryDirectory() as tmp:
            for name in ('build.py', 'app.js', 'style.css'):
                shutil.copy(HERE / name, tmp)
            runpy.run_path(f'{tmp}/build.py')
            cls.page = Path(tmp, 'index.html').read_text(encoding='utf-8')

    def test_index_html_is_what_build_py_makes(self):
        self.assertEqual(self.page, (HERE / 'index.html').read_text(encoding='utf-8'))

    def test_every_booked_flight_is_in_the_booked_list(self):
        tagged = set()  # days with the booked tag in their heading
        booked = []  # one entry per flight: its day, and its line in the list if the row has a departure
        for day, head, rows in re.findall(r'<article class="day [^>]*id="(d-\d{4})"><header>(.*?)</header>(.*?)</article>', self.page, re.S):
            date = f'{int(day[2:4])}/{int(day[4:])}'
            if '机票已订' in head:
                tagged.add(day)
            for time, title, text in re.findall(r'<li[^>]*><span class="tm">(.*?)</span><div><h3>(.*?)</h3>(.*?)</li>', rows, re.S):
                title = title.split(' <span')[0]
                if '机票已订' in head and title.endswith('起飞'):
                    booked.append((day, f'{date} {time}　{title}'))
                elif '机票已订' in title + text:
                    booked.append((day, None))
        part = self.page.split('已经订好的</h2>')[1].split('</section>')[0]
        listed = re.findall(r'href="#(d-\d{4})"><span><b>(.*?)</b>', part)
        self.assertEqual([day for day, _ in listed], [day for day, _ in booked])
        self.assertLessEqual(tagged, {day for day, _ in listed}, 'a day with the booked tag and no flight in the list')
        self.assertEqual(len(set(listed)), len(listed), 'two flights with the same line in the list')
        for (_, line), (_, departure) in zip(listed, booked):
            if departure:
                self.assertEqual(line, departure)
        self.assertLessEqual({'d-1225', 'd-1228'}, {day for day, _ in booked})  # booked, but without a departure time in the data


if __name__ == '__main__':
    unittest.main()
