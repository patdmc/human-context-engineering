"""One story, four facts, eight media. Figures are those on the reader's-context sheet, which lists their sources."""
from html import escape as e

FACTS = [("970 lines", "Reviewed with care, at 200 lines an hour, it takes 4 h 51 min. A 24-line change takes 7 min."),
         ("More at once, less found", "Reviewers found 59% of the planted defects in a small change, and 35% in a large one."),
         ("Last, less found", "61% found one defect when its file came first, and 36% when it came last. For a second defect, the gap was too small to tell from chance."),
         ("So", "Keep changes small, and put the part that decides first. Splitting one mixed change, in another study, cut false alarms and showed no gain in defects found.")]


def bar(y, label, frac, value, cls):
    return ('<text x="24" y="%d">%s</text><rect class="%s" x="190" y="%d" width="%.1f" height="30"/><text class="v" x="%.1f" y="%d">%s</text>'
            % (y + 21, e(label), cls, y, 300 * frac, 200 + 300 * frac, y + 21, e(value)))


def frame(i):
    """The inside of one 640 by 250 drawing."""
    head = '<text class="h" x="24" y="38">%s</text>' % e(("Time to review with care", "Planted defects found", "The same defect found", "What follows")[i])
    if i == 0:
        return head + bar(80, "24 lines", 24 / 970, "7 min", "good") + bar(140, "970 lines", 1, "4 h 51 min", "bad")
    if i == 1:
        return head + bar(80, "Small change", .59, "59%", "good") + bar(140, "Large change", .35, "35%", "bad")
    if i == 2:
        return head + bar(80, "Its file first", .61, "61%", "good") + bar(140, "Its file last", .36, "36%", "bad") + '<text x="24" y="222">A second defect: too close to tell from chance.</text>'
    def stack(x, at):
        return "".join('<rect class="%s" x="%d" y="%d" width="190" height="26"/>' % ("good" if k == at else "rest", x, 70 + k * 32) for k in range(4)) + (
            '<text class="in" x="%d" y="%d" text-anchor="middle">what decides</text>' % (x + 95, 89 + at * 32))
    return (head + stack(24, 3) + '<path class="ar" d="M240 130H350"/><path class="tip" d="M350 123L362 130L350 137z"/>' + stack(376, 0)
            + '<text x="24" y="232">Splitting a mixed change: fewer false alarms, no gain in defects.</text>')


def svg(i, extra=""):
    return '<svg viewBox="0 0 640 250" role="img" aria-label="%s"%s>%s</svg>' % (e(FACTS[i][1]), extra, frame(i))
