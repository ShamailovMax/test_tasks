import pandas as pd
import wikipediaapi as wiki
from config import email


wiki_wiki = wiki.Wikipedia(
    language='ru',
    user_agent=f'app/1.0 ({email})'
)

page = wiki_wiki.page("Районы и поселения Москвы")

if not page.exists():
    print("Страница не найдена!")
else:
    tables = pd.read_html(page.fullurl)

    df = tables[1]

    new_columns = {
        '№': 'Номер',
        'Название района[2]/ поселения[3][4]': 'Район',
        'Название cоответствующего  внутригородского  муниципального образования:  муниципального округа / поселения /  городского округа[5]': 'Муниципальное образование',
        'Админи- стративный  округ': 'Округ',
        'Площадь,[6][7] км²': 'Площадь_км2',
        'Население 2024[8], чел.': 'Население_2024',
        'Плотность населения 2024, чел. / км²': 'Плотность_населения',
        'Площадь жилого фонда (01.01.2010)[9], тыс. м²': 'Жилой_фонд_тыс_м2',
        'Жилплощадь на человека (01.01.2010), м²/чел.': 'Жилплощадь_на_человека_м2'
    }

    df.rename(columns=new_columns, inplace=True)

    if 'Население_2024' in df.columns:
        df['Население_2024'] = df['Население_2024'].str.replace(r'[^0-9]', '', regex=True)
        df['Население_2024'] = pd.to_numeric(df['Население_2024'], errors='coerce')

    df.to_csv('московские_районы.csv', index=False, encoding='utf-8-sig')
    print("Таблица успешно сохранена в CSV!")