"""Reference list (IEEE style), in order of first citation.

Chapters cite with cite('key'), which gives the number in brackets. Add new
references at the end, so the numbers already used in the text stay the same.
Links were checked on the access date shown.
"""

ACCESSED = '[Accessed: 16-Nov-2026].'

REFERENCES = [
    ('li2021',
     'H. Li, Y. Guo, H. Zhao, Y. Wang, and D. Chow, “Towards automated greenhouse: A state of '
     'the art review on greenhouse monitoring methods and technologies based on internet of '
     'things,” *Comput. Electron. Agric.*, vol. 191, Art. no. 106558, Dec. 2021, '
     'doi: 10.1016/j.compag.2021.106558.'),
    ('fao56',
     'R. G. Allen, L. S. Pereira, D. Raes, and M. Smith, *Crop Evapotranspiration: Guidelines for '
     'Computing Crop Water Requirements* (FAO Irrigation and Drainage Paper 56). Rome, Italy: FAO, '
     f'1998. [Online]. Available: https://www.fao.org/4/x0490e/x0490e00.htm {ACCESSED}'),
    ('astrom2008',
     'K. J. Åström and R. M. Murray, *Feedback Systems: An Introduction for Scientists '
     'and Engineers*. Princeton, NJ, USA: Princeton Univ. Press, 2008.'),
    ('ardiansah2020',
     'I. Ardiansah, N. Bafdal, E. Suryadi, and A. Bono, “Greenhouse monitoring and automation '
     'using Arduino: A review on precision farming and Internet of Things (IoT),” *Int. J. '
     'Adv. Sci. Eng. Inf. Technol.*, vol. 10, no. 2, pp. 703–709, Apr. 2020, '
     'doi: 10.18517/ijaseit.10.2.10249.'),
    ('angkasa2024',
     'M. I. B. Angkasa, R. T. Adek, and S. F. Anshari, “Full automation and control system '
     'based on IoT in a greenhouse (Case study: Faculty of Agriculture, Malikussaleh '
     'University),” in *Proc. Int. Conf. Multidisciplinary Engineering (ICOMDEN)*, vol. 2, '
     '2024. [Online]. Available: https://proceedings.unimal.ac.id/icomden/article/view/822 '
     f'{ACCESSED}'),
    ('instructables_auto',
     '“Automated Greenhouse,” Instructables. [Online]. Available: '
     f'https://www.instructables.com/Automated-Greenhouse/ {ACCESSED}'),
    ('instructables_grove',
     '“Arduino Grove WiFi Enabled Greenhouse,” Instructables. [Online]. Available: '
     f'https://www.instructables.com/Arduino-Grove-Greenhouse/ {ACCESSED}'),
    ('esp32',
     'Espressif Systems, “ESP32 Series Datasheet.” [Online]. Available: '
     'https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf '
     f'{ACCESSED}'),
    ('dht22',
     'Aosong Electronics, “Digital-output relative humidity & temperature sensor/module '
     'AM2302 (DHT22).” [Online]. Available: https://cdn-shop.adafruit.com/datasheets/'
     f'Digital+humidity+and+temperature+sensor+AM2302.pdf {ACCESSED}'),
    ('wokwi_ldr',
     '“wokwi-photoresistor-sensor Reference,” Wokwi Docs. [Online]. Available: '
     f'https://docs.wokwi.com/parts/wokwi-photoresistor-sensor {ACCESSED}'),
    ('wokwi',
     '“Wokwi Documentation.” [Online]. Available: https://docs.wokwi.com/ '
     f'{ACCESSED}'),
    ('wokwi_wifi',
     '“ESP32 WiFi Networking,” Wokwi Docs. [Online]. Available: '
     f'https://docs.wokwi.com/guides/esp32-wifi {ACCESSED}'),
    ('vscode',
     'Microsoft, “Visual Studio Code Documentation.” [Online]. Available: '
     f'https://code.visualstudio.com/docs {ACCESSED}'),
    ('platformio',
     '“What is PlatformIO?” PlatformIO Documentation. [Online]. Available: '
     f'https://docs.platformio.org/en/latest/what-is-platformio.html {ACCESSED}'),
    ('rtdb',
     'Google, “Firebase Realtime Database,” Firebase Documentation. [Online]. Available: '
     f'https://firebase.google.com/docs/database {ACCESSED}'),
    ('rtdb_rest',
     'Google, “Installation & Setup for REST API,” Firebase Documentation. [Online]. '
     f'Available: https://firebase.google.com/docs/database/rest/start {ACCESSED}'),
    ('hosting',
     'Google, “Firebase Hosting,” Firebase Documentation. [Online]. Available: '
     f'https://firebase.google.com/docs/hosting {ACCESSED}'),
    ('mdn_js',
     '“JavaScript,” MDN Web Docs. [Online]. Available: '
     f'https://developer.mozilla.org/en-US/docs/Web/JavaScript {ACCESSED}'),
    ('chartjs',
     '“Chart.js Documentation.” [Online]. Available: '
     f'https://www.chartjs.org/docs/latest/ {ACCESSED}'),
    ('git',
     '“Git Documentation.” [Online]. Available: https://git-scm.com/doc '
     f'{ACCESSED}'),
]

_NUMBER = {key: n for n, (key, _text) in enumerate(REFERENCES, 1)}


def cite(*keys):
    """Citation marks for one or more references, e.g. cite('esp32') -> '[8]'."""
    return ', '.join(f'[{_NUMBER[key]}]' for key in keys)


def build(b):
    """The reference list page."""
    b.par('Page Title', 'REFERENCES')
    for n, (_key, text) in enumerate(REFERENCES, 1):
        b.par('Reference Entry', f'[{n}]\t{text}')
