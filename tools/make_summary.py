import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAPTERS = [
    'ch00-prelim', 'ch01-linear-equations', 'ch02-echelon-forms', 'ch03-vector-spaces',
    'ch04-subspaces', 'ch05-linear-independence', 'ch06-basis-dimension', 'ch07-rank',
    'ch08-inner-product', 'ch09-orthogonality', 'ch10-inverse', 'ch11-linear-maps',
    'ch12-change-of-basis',
]
STEP = ('definition', 'theorem', 'lemma', 'corollary', 'example', 'exercise')
KEEP = {'theorem': ('قضیه', 'sumthm'), 'lemma': ('لم', 'sumlem'), 'corollary': ('نتیجه', 'sumlem')}
FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')

S, P, J = 's', 'p', 'j'
STATUS = {
    '1-2': S, '1-4': P, '1-5': J, '1-10': P, '1-12': S, '1-14': P, '1-17': S, '1-19': S, '1-20': S,
    '2-3': S, '2-6': S, '2-8': J, '2-10': S, '2-11': S, '2-14': S, '2-15': P, '2-16': S, '2-17': S, '2-20': S,
    '3-3': J,
    '4-2': S, '4-4': S, '4-5': S, '4-7': P, '4-10': P, '4-12': S,
    '5-3': S, '5-4': S, '5-5': S, '5-7': S, '5-8': S, '5-9': S, '5-10': S, '5-13': S,
    '6-4': S, '6-5': S, '6-6': S, '6-8': S, '6-9': S, '6-10': S, '6-11': S, '6-12': S, '6-13': S, '6-14': S, '6-18': J,
    '7-2': S, '7-3': S, '7-4': S, '7-7': S, '7-10': S, '7-11': S, '7-12': S, '7-13': S, '7-14': S, '7-16': S,
    '7-17': S, '7-19': P, '7-20': S,
    '8-2': S, '8-3': S, '8-7': P, '8-14': P, '8-15': S, '8-17': S, '8-19': P,
    '9-2': S, '9-3': S, '9-6': S, '9-9': S, '9-10': S, '9-13': S, '9-14': S, '9-15': P,
    '10-2': S, '10-3': S, '10-5': S, '10-8': S, '10-10': S, '10-11': S, '10-13': S, '10-14': S, '10-15': S,
    '10-16': S, '10-17': S,
    '11-2': S, '11-4': S, '11-6': S, '11-9': S, '11-10': S, '11-11': S, '11-13': S, '11-15': S, '11-17': S, '11-19': S,
    '12-2': S, '12-6': S, '12-8': S, '12-9': P,
}
NOTES = {
    '1-4': 'اسلاید ۱ فقط تقارن را گفته است. در اسلاید ۸ ضرب نقطه‌ای «ضرب داخلی استاندارد» است، پس بقیه‌ی ویژگی‌ها از اصول ضرب داخلی می‌آیند.',
    '1-5': 'در اسلاید فقط شهود «طول سایه» آمده است.',
    '1-10': 'یکتایی وارون و $(AB)^{-1}=B^{-1}A^{-1}$ در اسلاید ۱۰ هست، ولی این فرمول به‌صورت کلی نیامده است: $(AB)\\T=B\\T A\\T$.',
    '1-14': 'صریح نیامده، ولی کل روش حذف گاوسی در اسلایدها بر همین پایه است.',
    '2-15': 'همان قضیه‌ی ۳ اسلاید ۵ است: بیش از $n$ بردار در $\\R^n$ وابسته‌اند.',
    '4-7': 'زیرفضا بودن در اسلاید هست (قضیه‌ی ۶). «کوچک‌ترین زیرفضا» نیامده است.',
    '4-10': 'زیرفضا بودن در اسلاید هست (قضیه‌ی ۷). «کوچک‌ترین زیرفضا» نیامده است.',
    '7-19': 'همه‌ی بندها جز (ح) در «قضیه‌ی ماتریس وارون‌پذیر» اسلاید ۱۰ هست. بند (ح)، یعنی حاصل‌ضرب ماتریس‌های مقدماتی، نیامده است.',
    '8-7': 'بخش اول، قضیه‌ی ۴ اسلاید ۸ است. بخش دوم، یعنی شرط تقارن ($f$ متقارن است اگر و تنها اگر $A\\T=A$)، نیامده است.',
    '8-14': 'به‌صورت قضیه نیامده، ولی در اثبات قضیه‌ی ۴ اسلاید ۸ از آن استفاده شده است.',
    '8-19': 'به‌صورت قضیه نیامده. فقط جدول مقایسه‌ی نُرم و فاصله در اسلاید ۸ هست.',
    '9-15': 'در اسلاید ۷ و شکل چهار زیرفضا (اسلاید ۹) فقط «عمود بودن» آمده است. برابری با مکمل متعامد نیامده است.',
    '12-9': 'صریح نیامده، ولی در مثال یکریختی اسلاید ۱۱ و ۱۲ از آن استفاده شده است.',
}
TAGS = {
    S: 'در اسلاید آمده است و بدون اثبات می‌شود از آن استفاده کرد.',
    P: 'فقط به‌طور ضمنی یا بخشی از آن در اسلاید آمده است. اگر استفاده‌اش کردی، یک خط توجیه هم بنویس.',
    J: 'در اسلاید نیامده است. اگر استفاده‌اش کردی، اثباتش را هم بنویس.',
}
SLIDE_EXTRAS = [
    ('۱', 'هم‌ارزی سطری بازتابی، متقارن و متعدی است.'),
    ('۵', 'هر مجموعه با $p\\le n$ بردار در $\\R^n$ ممکن است مستقل باشد.'),
    ('۶', 'برای سه زیرفضا فقط نامساوی برقرار است و برابری لزوماً درست نیست:\\[\\begin{aligned}\\dim(W_1+W_2+W_3)\\le{}&\\dim W_1+\\dim W_2+\\dim W_3-\\dim(W_1\\cap W_2)\\\\&-\\dim(W_2\\cap W_3)-\\dim(W_1\\cap W_3)+\\dim(W_1\\cap W_2\\cap W_3).\\end{aligned}\\]'),
    ('۷', 'جدول چهار زیرفضا: ابعاد $\\Row(A)$، $\\Nul(A)$، $\\Col(A)$ و $\\Nul(A\\T)$ به ترتیب $r$، $n-r$، $r$ و $m-r$ است. $A\\vx=\\vb$ جواب دارد اگر و تنها اگر $\\vb\\in\\Col(A)$، و جواب عمومی $\\vx_p+\\Nul(A)$ است.'),
    ('۸', 'هر ضرب داخلی یک نُرم می‌سازد، ولی هر نُرمی از یک ضرب داخلی نمی‌آید. همچنین برای هر $\\vv$ داریم $\\inner{\\zero}{\\vv}=0$ و $\\inner{\\vv}{\\zero}=0$.'),
    ('۹', 'گرام-اشمیت زودتر متوقف می‌شود اگر و تنها اگر بردارها وابسته باشند. دو زیرفضا می‌توانند بر هم عمود باشند، بی‌آنکه مکمل متعامد هم باشند.'),
    ('۱۰', 'هر بردار ستونی ناصفر وارون چپ دارد و وارون چپ یکتا نیست. ماتریس پهن وارون چپ ندارد.'),
    ('۱۰', 'اگر ستون‌های $A$ یکامتعامد باشند، $A\\T$ وارون چپ آن است.'),
    ('۱۰', 'اگر $A\\vx=\\vb$ سازگار باشد و $BA=I$، جواب یکتا و برابر $\\vx=B\\vb$ است. اگر $AX=I$، آن‌گاه $\\vx=X\\vb$ یک جواب است.'),
    ('۱۰', 'برای ماتریس $2\\times2$: اگر $ad-bc\\neq0$، وارون برابر $\\frac{1}{ad-bc}\\begin{bmatrix}d&-b\\\\-c&a\\end{bmatrix}$ است؛ و $A$ وارون‌پذیر است اگر و تنها اگر $\\det A\\neq0$.'),
    ('۱۰', '$(A\\T)^{-1}=(A^{-1})\\T$، $(cA)^{-1}=\\frac1cA^{-1}$ و $A^kA^l=A^{k+l}$ برای هر $k,l$ صحیح.'),
    ('۱۱', '$T(\\zero)=\\zero$ و $T$ ترکیب‌های خطی را حفظ می‌کند. ترکیب $ST$ دو نگاشت خطی، خطی است. انتقال با $\\vb\\neq\\zero$ خطی نیست.'),
    ('۱۱', 'ماتریس دوران، تصویر روی خط ($P$) و بازتاب ($R=2P-I$) در $\\R^2$.'),
    ('۱۱', 'برای ماتریس مربعی، تبدیل $\\vx\\mapsto A\\vx$ یک‌به‌یک است اگر و تنها اگر پوشا باشد. اگر $T:\\R^m\\to\\R^n$ یک‌به‌یک و پوشا باشد، $m=n$.'),
    ('۱۱', 'وارون یک یکریختی و ترکیب دو یکریختی، یکریختی است. پس یکریختی رابطه‌ای متعدی است.'),
]


def match_brace(s, i):
    depth = 0
    for k in range(i, len(s)):
        if s[k] == '\\':
            continue
        if s[k] == '{' and (k == 0 or s[k - 1] != '\\'):
            depth += 1
        elif s[k] == '}' and s[k - 1] != '\\':
            depth -= 1
            if depth == 0:
                return k
    raise ValueError('unbalanced')


def match_bracket(s, i):
    depth = 0
    brace = 0
    for k in range(i, len(s)):
        c = s[k]
        if c == '{' and s[k - 1] != '\\':
            brace += 1
        elif c == '}' and s[k - 1] != '\\':
            brace -= 1
        elif brace == 0 and c == '[':
            depth += 1
        elif brace == 0 and c == ']':
            depth -= 1
            if depth == 0:
                return k
    raise ValueError('unbalanced bracket')


def strip_cmd(s, name):
    out = []
    i = 0
    pat = re.compile(r'\\%s\{' % name)
    while True:
        m = pat.search(s, i)
        if not m:
            out.append(s[i:])
            return ''.join(out)
        out.append(s[i:m.start()])
        i = match_brace(s, m.end() - 1) + 1


def clean(body):
    body = strip_cmd(body, 'label')
    body = strip_cmd(body, 'footnote')
    return body.strip('\n') + '\n'


def chapter_title(s):
    m = re.search(r'\\chapter\{', s)
    return s[m.end():match_brace(s, m.end() - 1)]


def collect(name, num):
    s = open(os.path.join(ROOT, 'chapters', name + '.tex'), encoding='utf-8').read()
    cut = s.find('\\subsection*{تمرین‌ها}')
    body_part = s if cut < 0 else s[:cut]
    items = []
    counter = 0
    pat = re.compile(r'\\begin\{(%s|summary|keyformula)\}' % '|'.join(STEP))
    i = 0
    depth_skip = 0
    while True:
        m = pat.search(body_part, i)
        if not m:
            break
        kind = m.group(1)
        j = m.end()
        opt = ''
        if j < len(body_part) and body_part[j] == '[':
            k = match_bracket(body_part, j)
            opt = body_part[j + 1:k]
            j = k + 1
        end = body_part.find('\\end{%s}' % kind, j)
        content = body_part[j:end]
        if kind in STEP:
            counter += 1
        if kind in KEEP:
            word, env = KEEP[kind]
            title = '%s \\sumnum{%d}{%d}' % (word, num, counter)
            if opt.strip():
                title += '\\ (%s)' % opt.strip()
            key = '%d-%d' % (num, counter)
            tag = '\\slidetag{%s}{%s}\n' % (STATUS[key], NOTES.get(key, ''))
            items.append(('box', env, title, tag + clean(content), key, opt.strip()))
        elif kind == 'summary':
            items.append(('summary', 'summary', opt.strip(), clean(content)))
        elif kind == 'keyformula' and not inside_kept(body_part, m.start()):
            items.append(('key', 'keyformula', opt, clean(content)))
        i = end + len('\\end{%s}' % kind) if kind in KEEP or kind == 'summary' else j
    return chapter_title(s), items


def inside_kept(s, pos):
    for kind in list(KEEP) + ['definition', 'note', 'warning', 'intuition', 'example', 'proof', 'solution']:
        b = s.rfind('\\begin{%s}' % kind, 0, pos)
        if b >= 0 and s.find('\\end{%s}' % kind, b) > pos:
            return True
    return False


def build():
    out = ['\\chapter{خلاصه‌ی میان‌ترم}\n\\label{app:summary}\n\n',
           'این پیوست همه‌ی قضیه‌ها، لم‌ها و نتیجه‌های فصل ۰ تا فصل ۱۲ (تا پایان تغییر پایه) را به ترتیب و بدون اثبات کنار هم آورده است؛ '
           'در پایان هر بخش هم نکته‌های کلیدی همان فصل آمده است. شماره‌ی هر قضیه همان شماره‌ی آن در متن جزوه است تا اثباتش را راحت پیدا کنید.\n\n',
           'بالای هر قضیه یک برچسب آمده که می‌گوید آن قضیه در اسلایدهای درس هست یا نه:\n'
           '\\begin{itemize}\n'
           + ''.join('  \\item \\slidebadge{%s} --- %s\n' % (k, TAGS[k]) for k in (S, P, J)) +
           '\\end{itemize}\n'
           'فهرست کامل این دسته‌بندی در آخر همین پیوست آمده است (بخش «چه چیزهایی را بدون اثبات استفاده کنم؟»).\n\n']
    groups = {S: [], P: [], J: []}
    for idx, name in enumerate(CHAPTERS):
        title, items = collect(name, idx)
        if not items:
            continue
        out.append('\\section{فصل %s: %s}\n\n' % (str(idx).translate(FA), title))
        for item in items:
            kind, env, title_or_opt, content = item[:4]
            if kind == 'box':
                key, opt = item[4], item[5]
                groups[STATUS[key]].append((idx, key, title_or_opt.split('\\ (')[0], opt))
                out.append('\\begin{%s}[%s]\n%s\\end{%s}\n\n' % (env, title_or_opt, content, env))
            elif kind == 'summary':
                out.append('\\begin{summary}[نکته‌های کلیدی]\n%s\\end{summary}\n\n' % content)
            else:
                opt = '[%s]' % title_or_opt if title_or_opt else ''
                out.append('\\begin{keyformula}%s\n%s\\end{keyformula}\n\n' % (opt, content))
    out.append(allowed_section(groups))
    return ''.join(out)


def allowed_section(groups):
    out = ['\\section{چه چیزهایی را بدون اثبات استفاده کنم؟}\n\\label{sec:allowed}\n\n',
           'سر امتحان از هر چیزی که در اسلایدهای درس گفته شده می‌توان بدون اثبات استفاده کرد. '
           'این دسته‌بندی با مقایسه‌ی تک‌تک قضیه‌های جزوه با اسلایدهای نیم‌سال اول ۱۴۰۵--۱۴۰۶ '
           '(سایت درس، اسلاید ۱ تا ۱۲) انجام شده است. شماره‌ی هر اسلاید همان شماره‌ی فصل جزوه است. '
           'اگر استاد چیز دیگری گفته باشد، حرف استاد ملاک است.\n\n']
    out.append('\\subsection*{در اسلاید آمده‌اند (بدون اثبات قابل استفاده)}\n\n\\begin{itemize}\n')
    by_ch = {}
    for idx, key, title, opt in groups[S]:
        by_ch.setdefault(idx, []).append(key.split('-')[1])
    for idx in sorted(by_ch):
        nums = '، '.join('\\sumnum{%d}{%s}' % (idx, n) for n in by_ch[idx])
        out.append('  \\item \\textbf{فصل %s:} %s\n' % (str(idx).translate(FA), nums))
    out.append('\\end{itemize}\n\n')
    for k, head in ((P, 'ضمنی یا بخشی در اسلاید (با یک خط توجیه)'), (J, 'در اسلاید نیامده‌اند (اگر استفاده کردی، اثبات کن)')):
        out.append('\\subsection*{%s}\n\n\\begin{itemize}\n' % head)
        for idx, key, title, opt in groups[k]:
            name = (' (%s)' % opt) if opt else ''
            note = NOTES.get(key, '')
            out.append('  \\item \\textbf{%s}%s%s\n' % (title, name, (': ' + note) if note else ''))
        out.append('\\end{itemize}\n\n')
    out.append('\\subsection*{نکته‌های دیگری از اسلایدها}\n\n'
               'این‌ها هم در اسلایدها آمده‌اند و بدون اثبات قابل استفاده‌اند، هرچند در فهرست قضیه‌های بالا نیستند:\n'
               '\\begin{itemize}\n')
    for deck, text in SLIDE_EXTRAS:
        out.append('  \\item \\textbf{اسلاید %s:} %s\n' % (deck, text))
    out.append('\\end{itemize}\n')
    return ''.join(out)


def check(aux_path):
    if not os.path.exists(aux_path):
        return
    aux = open(aux_path, encoding='utf-8').read()
    labels = dict(re.findall(r'\\newlabel\{([^}]*)\}\{\{([^}]*)\}', aux))
    bad = 0
    for idx, name in enumerate(CHAPTERS):
        s = open(os.path.join(ROOT, 'chapters', name + '.tex'), encoding='utf-8').read()
        counter = 0
        for m in re.finditer(r'\\begin\{(%s)\}(?:\[[^\n]*?\])?((?:\s*\\label\{[^}]*\})*)' % '|'.join(STEP), s):
            counter += 1
            for lab in re.findall(r'\\label\{([^}]*)\}', m.group(2)):
                want = '%d-%d' % (idx, counter)
                if labels.get(lab) not in (None, want):
                    bad += 1
                    print('mismatch', lab, labels.get(lab), want, file=sys.stderr)
    if bad:
        sys.exit(1)


if __name__ == '__main__':
    check(os.path.join(ROOT, 'build', 'jozve.aux'))
    open(os.path.join(ROOT, 'chapters', 'summary.tex'), 'w', encoding='utf-8').write(build())
