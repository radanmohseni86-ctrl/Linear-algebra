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
            items.append(('box', env, title, clean(content)))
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
           'در پایان هر بخش هم نکته‌های کلیدی همان فصل آمده است. شماره‌ی هر قضیه همان شماره‌ی آن در متن جزوه است تا اثباتش را راحت پیدا کنید.\n\n']
    for idx, name in enumerate(CHAPTERS):
        title, items = collect(name, idx)
        if not items:
            continue
        out.append('\\section{فصل %s: %s}\n\n' % (str(idx).translate(FA), title))
        for kind, env, title_or_opt, content in items:
            if kind == 'box':
                out.append('\\begin{%s}[%s]\n%s\\end{%s}\n\n' % (env, title_or_opt, content, env))
            elif kind == 'summary':
                out.append('\\begin{summary}[نکته‌های کلیدی]\n%s\\end{summary}\n\n' % content)
            else:
                opt = '[%s]' % title_or_opt if title_or_opt else ''
                out.append('\\begin{keyformula}%s\n%s\\end{keyformula}\n\n' % (opt, content))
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
