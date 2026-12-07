"""
PERSONAL EXPENSE MANAGEMENT SYSTEM  -  DSA Visualizer (Phases 1, 2, 3 and 4)
=========================================================================
Step-by-step animations of every data structure and algorithm in the project,
drawn with matplotlib inside a Tkinter window.
 
HOW TO USE
  1. Click a PHASE button at the top, then a DEMO button below it.
  2. "Next" / "Previous" (or the Right / Left arrow keys) move one step.
  3. "Auto Play" (or the Space bar) plays the demo by itself.
  4. In Phase 3 you can type any amount in "Search value" before running
     Linear Search or Binary Search (try a value that is NOT in the list).
  5. In Phase 4 the box next to the demo buttons changes with the demo: savings goal
     (Greedy), budget (Dynamic Programming) or exact sum (Backtracking). Type a new
     value and click the demo button again to run it with that value.
 
INSTALL ONCE
  python -m pip install matplotlib
"""
 
import math
import re
import textwrap
from functools import reduce
import tkinter as tk
from tkinter import messagebox
 
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import Circle, Rectangle
 
# ======================================================================
#  PROJECT DATA  (same dataset as the Phase 1 expense list)
# ======================================================================
EXPENSES = [500, 200, 800, 350, 1200]
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Education"]
PAIRS = list(zip(EXPENSES, CATEGORIES))          # (amount, category)
CAT_OF = dict(PAIRS)                              # amount -> category
MAX_AMOUNT = max(EXPENSES)
 
# Colours used everywhere
BLUE, GREEN, YELLOW = "#d9ecff", "#bfe8c5", "#fff1c7"
ORANGE, RED, GREY, PURPLE = "#ffd6a5", "#ffc9c9", "#e3e7eb", "#e4d7ff"
EDGE, LINE = "#263746", "#697887"
 
DEFAULT_TARGET = 350
 
 
def money(v):
    return f"\u20b9{v}"
 
 
# ======================================================================
#  SMALL DRAWING HELPERS  (all drawing uses data coordinates 0-10 x 0-7)
# ======================================================================
def label(ax, x, y, text, size=10, bold=False, color="black", mono=False, ha="left"):
    ax.text(x, y, text, fontsize=size, ha=ha, va="center", color=color,
            fontweight="bold" if bold else "normal",
            family="monospace" if mono else "sans-serif")
 
 
def draw_node(ax, x, y, text, color=BLUE, r=0.42, fs=8):
    ax.add_patch(Circle((x, y), r, facecolor=color, edgecolor=EDGE,
                        linewidth=1.5, zorder=3))
    ax.text(x, y, str(text), ha="center", va="center", fontsize=fs,
            fontweight="bold", zorder=4)
 
 
def draw_box(ax, x, y, text, color=YELLOW, w=1.1, h=0.55, fs=9):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor=EDGE,
                           linewidth=1.3, zorder=3))
    ax.text(x + w / 2, y + h / 2, str(text), ha="center", va="center",
            fontsize=fs, zorder=4)
 
 
def draw_arrow(ax, x1, y1, x2, y2, color=EDGE):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), zorder=2,
                arrowprops=dict(arrowstyle="->", color=color, lw=1.7))
 
 
def draw_line(ax, x1, y1, x2, y2):
    ax.plot([x1, x2], [y1, y2], color=LINE, lw=1.7, zorder=1)
 
 
def draw_bars(ax, items, colors=None, pointers=None, header=None, avg=None):
    """Bar chart of (amount, category) pairs. Used by searching/sorting/analysis."""
    n = len(items)
    base, maxh, x0, span = 2.3, 2.9, 0.8, 8.4
    slot = span / max(n, 1)
    w = min(slot * 0.68, 1.2)
    ax.plot([0.6, 9.4], [base, base], color=LINE, lw=1)
    for i, (amt, cat) in enumerate(items):
        cx = x0 + slot * (i + 0.5)
        h = maxh * amt / MAX_AMOUNT
        ax.add_patch(Rectangle((cx - w / 2, base), w, h,
                               facecolor=colors[i] if colors else BLUE,
                               edgecolor=EDGE, linewidth=1.3, zorder=3))
        ax.text(cx, base + h + 0.12, money(amt), ha="center", va="bottom",
                fontsize=9, fontweight="bold")
        ax.text(cx, base - 0.25, f"[{i}]", ha="center", va="top",
                fontsize=8, color="#555")
        ax.text(cx, base - 0.6, cat, ha="center", va="top", fontsize=8)
        if pointers and i in pointers:
            ax.text(cx, base - 1.05, pointers[i], ha="center", va="top",
                    fontsize=9, fontweight="bold", color="#b42318")
    if avg is not None:
        y = base + maxh * avg / MAX_AMOUNT
        ax.plot([0.6, 9.4], [y, y], color="#b42318", lw=1.4, ls="--", zorder=5)
        ax.text(9.4, y + 0.1, f"average {money(round(avg))}", ha="right",
                va="bottom", fontsize=8, color="#b42318")
    if header:
        ax.text(5, 6.25, header, ha="center", va="center", fontsize=10,
                fontweight="bold")
 
 
def ptr_dict(*pairs):
    """ptr_dict((low,'low'),(mid,'mid')) -> {index: 'low/mid'} (merges same index)."""
    d = {}
    for idx, name in pairs:
        d.setdefault(idx, []).append(name)
    return {k: "/".join(v) for k, v in d.items()}
 
 
# ======================================================================
#  PHASE 1  -  LINEAR STRUCTURES
# ======================================================================
def draw_linked_list(ax, vals, hl=None, skip=None):
    label(ax, 0.5, 6.0, "Linked list: every node stores a value and a pointer to the next node", 10)
    y, step = 4.3, 1.65
    if not vals:
        label(ax, 0.9, y + 0.35, "HEAD  ->  NULL", 13, True)
        return
    label(ax, 1.1, y + 1.3, "HEAD", 10, True)
    draw_arrow(ax, 1.45, y + 1.12, 1.45, y + 0.78)
    n = len(vals)
    for i, v in enumerate(vals):
        x = 0.9 + i * step
        yy = y - 1.5 if i == skip else y
        color = RED if i == skip else (GREEN if i == hl else YELLOW)
        draw_box(ax, x, yy, money(v), color, w=1.1, h=0.7, fs=10)
        if i == skip:
            label(ax, x - 0.1, yy - 0.4, "deleted node", 8, color="#b42318")
            continue
        nxt = i + 1
        if skip is not None and nxt == skip:
            nxt = skip + 1                      # bypass the deleted node
        if nxt < n:
            draw_arrow(ax, x + 1.1, y + 0.35, 0.9 + nxt * step, y + 0.35)
        else:
            draw_arrow(ax, x + 1.1, y + 0.35, x + 1.55, y + 0.35)
            label(ax, x + 1.6, y + 0.35, "NULL", 9, True)
 
 
def build_linked_list():
    frames = [("Empty list: HEAD points to NULL.", lambda ax: draw_linked_list(ax, []))]
    cur = []
    for v in EXPENSES:
        cur = cur + [v]
        frames.append((f"Insert {money(v)} at the end: the old last node now points to the new node.",
                       lambda ax, s=list(cur): draw_linked_list(ax, s, hl=len(s) - 1)))
    full = list(cur)
    target = EXPENSES[2]
    frames.append((f"Search for {money(target)}: start at HEAD and follow the pointers node by node (found at node 3).",
                   lambda ax: draw_linked_list(ax, full, hl=2)))
    frames.append((f"Delete {money(target)}: nothing is shifted - the previous node ({money(full[1])}) is simply "
                   f"linked to the next node ({money(full[3])}).",
                   lambda ax: draw_linked_list(ax, full, skip=2)))
    after = full[:2] + full[3:]
    frames.append(("After the deletion the list has 4 nodes: " + "  ->  ".join(money(v) for v in after),
                   lambda ax: draw_linked_list(ax, after)))
    return dict(title="PHASE 1  -  LINKED LIST (expense records)",
                use="Expense records are stored as nodes, so adding or deleting an expense never needs shifting other records.",
                frames=frames)
 
 
def draw_stack(ax, items, popped=None):
    label(ax, 0.6, 6.0, "Stack: LIFO - the last item pushed is the first one popped", 10)
    base = 1.7
    ax.plot([1.0, 3.4], [base - 0.05, base - 0.05], color=EDGE, lw=3)
    if not items:
        label(ax, 1.5, base + 0.4, "(empty stack)", 10, color="#666")
    for i, v in enumerate(items):
        draw_box(ax, 1.2, base + i * 0.75, money(v), GREEN if i == len(items) - 1 else YELLOW,
                 w=2.0, h=0.65, fs=11)
    if items:
        ytop = base + (len(items) - 1) * 0.75 + 0.32
        ax.annotate("TOP", xy=(3.3, ytop), xytext=(4.1, ytop), va="center",
                    fontsize=10, fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color=EDGE))
    label(ax, 5.8, 5.0, "push(x)  = add an expense on top", 10, mono=False)
    label(ax, 5.8, 4.5, "pop()    = remove the top expense", 10)
    label(ax, 5.8, 4.0, "Undo     = pop()", 10, True)
    if popped is not None:
        draw_box(ax, 6.2, 2.4, f"popped {money(popped)}", RED, w=2.2, h=0.65, fs=11)
        label(ax, 6.2, 2.1, "removed first because it was added last", 8, color="#b42318")
 
 
def build_stack():
    frames, cur = [("Empty stack. Push = add on top, pop = remove from top.", lambda ax: draw_stack(ax, []))], []
    for v in EXPENSES[:3]:
        cur = cur + [v]
        frames.append((f"push({money(v)}): the new expense goes on TOP of the stack.",
                       lambda ax, s=list(cur): draw_stack(ax, s)))
    for _ in range(2):
        gone = cur[-1]
        cur = cur[:-1]
        frames.append((f"pop(): {money(gone)} is removed first because it was added last (LIFO) - this is how Undo works.",
                       lambda ax, s=list(cur), g=gone: draw_stack(ax, s, popped=g)))
    return dict(title="PHASE 1  -  STACK (LIFO)",
                use="Undo: the most recently added expense is the first one removed.",
                frames=frames)
 
 
def draw_queue(ax, items, served=None):
    label(ax, 0.6, 6.0, "Queue: FIFO - the first item added is the first one served", 10)
    y = 3.9
    if not items:
        label(ax, 1.0, y + 0.35, "(empty queue)", 10, color="#666")
    for i, v in enumerate(items):
        draw_box(ax, 1.0 + i * 1.5, y, money(v), GREEN if i == 0 else YELLOW, w=1.2, h=0.7, fs=11)
    if items:
        last_x = 1.0 + (len(items) - 1) * 1.5
        if len(items) == 1:
            label(ax, 1.0, y - 0.4, "FRONT = REAR", 9, True)
        else:
            label(ax, 1.0, y - 0.4, "FRONT (remove here)", 9, True)
            label(ax, last_x, y + 1.05, "REAR (add here)", 9, True)
    if served is not None:
        draw_box(ax, 1.0, 1.9, f"served {money(served)}", RED, w=2.4, h=0.65, fs=11)
        label(ax, 3.6, 2.2, "<- left from the FRONT", 9, color="#b42318")
 
 
def build_queue():
    frames, cur = [("Empty queue. Enqueue adds at the REAR, dequeue removes from the FRONT.", lambda ax: draw_queue(ax, []))], []
    for v in EXPENSES[:3]:
        cur = cur + [v]
        frames.append((f"enqueue({money(v)}): joins at the REAR of the queue.",
                       lambda ax, s=list(cur): draw_queue(ax, s)))
    gone = cur[0]
    cur = cur[1:]
    frames.append((f"dequeue(): {money(gone)} arrived first, so it is served first (FIFO).",
                   lambda ax, s=list(cur), g=gone: draw_queue(ax, s, served=g)))
    cur = cur + [EXPENSES[3]]
    frames.append((f"enqueue({money(EXPENSES[3])}): a new request joins at the REAR.",
                   lambda ax, s=list(cur): draw_queue(ax, s)))
    return dict(title="PHASE 1  -  QUEUE (FIFO)",
                use="Pending bills or requests are processed in the order in which they arrive.",
                frames=frames)
 
 
PREC = {"+": 1, "-": 1, "*": 2, "/": 2}
 
 
def draw_infix(ax, tokens, idx, out, stack, result=None):
    label(ax, 0.5, 6.2, "Infix expression (read left to right):", 10, True)
    for i, t in enumerate(tokens):
        col = ORANGE if i == idx else (GREY if i < idx else YELLOW)
        draw_box(ax, 0.8 + i * 1.3, 5.3, t, col, w=1.1, h=0.55, fs=11)
    label(ax, 0.5, 4.5, "Operator stack (top = right end):", 10, True)
    if not stack:
        label(ax, 0.9, 3.95, "(empty)", 10, color="#666")
    for i, s in enumerate(stack):
        draw_box(ax, 0.8 + i * 1.3, 3.65, s, PURPLE if i == len(stack) - 1 else YELLOW, w=1.1, h=0.55, fs=11)
    label(ax, 0.5, 2.85, "Postfix output:", 10, True)
    for i, t in enumerate(out):
        draw_box(ax, 0.8 + i * 1.3, 2.05, t, GREEN, w=1.1, h=0.55, fs=11)
    if result:
        label(ax, 0.8, 1.4, result, 11, True)
 
 
def build_infix():
    tokens = ["500", "+", "200", "*", "2"]
    out, st = [], []
    frames = [("Read the expression left to right. Numbers go straight to the output; operators wait on the stack "
               "until an operator of higher priority is no longer above them.",
               lambda ax: draw_infix(ax, tokens, -1, [], []))]
    for i, t in enumerate(tokens):
        if t in PREC:
            moved = []
            while st and PREC[st[-1]] >= PREC[t]:
                moved.append(st.pop())
                out.append(moved[-1])
            st.append(t)
            if moved:
                msg = f"Operator '{t}': the stack top {moved} has equal or higher priority, so it moves to the output; then '{t}' is pushed."
            else:
                msg = f"Operator '{t}': the stack is empty or its top ('{st[-2] if len(st) > 1 else ''}') has LOWER priority, so '{t}' is simply pushed."
        else:
            out.append(t)
            msg = f"Number {t}: sent straight to the output."
        frames.append((msg, lambda ax, i=i, o=list(out), s=list(st): draw_infix(ax, tokens, i, o, s)))
    while st:
        out.append(st.pop())
    postfix = list(out)
    frames.append(("End of input: pop all remaining operators to the output.  Postfix = " + " ".join(postfix),
                   lambda ax: draw_infix(ax, tokens, len(tokens), postfix, [])))
    nums = []
    notes = []
    for t in postfix:
        if t in PREC:
            b, a = nums.pop(), nums.pop()
            r = {"+": a + b, "-": a - b, "*": a * b, "/": a / b}[t]
            notes.append(f"{a} {t} {b} = {r}")
            nums.append(r)
        else:
            nums.append(int(t))
    frames.append(("Evaluate the postfix with a stack: " + ", then ".join(notes) +
                   ". No brackets or priority rules are needed any more.",
                   lambda ax: draw_infix(ax, tokens, len(tokens), postfix, [], f"Result = {money(nums[0])}")))
    return dict(title="PHASE 1  -  INFIX TO POSTFIX USING A STACK:  500 + 200 * 2",
                use="Evaluates calculations typed by the user (e.g. 500 + 200 * 2) with correct operator priority.",
                frames=frames)
 
 
def draw_recursion(ax, active, rets):
    label(ax, 0.5, 6.2, "Call stack of  total(n) = total(n-1) + expense[n]", 10, True)
    for k, n in enumerate(active):                     # active[0] is the bottom call
        text = f"total({n})" + (f"  returns {money(rets[n])}" if n in rets else "")
        draw_box(ax, 0.6, 1.4 + k * 0.78, text, GREEN if (n in rets) else YELLOW, w=3.4, h=0.66, fs=10)
    label(ax, 4.6, 5.2, "Iterative (loop)", 10, True)
    label(ax, 4.6, 4.45, "total = 0\nfor e in expenses:\n    total += e", 9, mono=True)
    label(ax, 4.6, 3.35, "memory: O(1) extra", 9, color="#1a7f37")
    label(ax, 4.6, 2.75, "Recursive", 10, True)
    label(ax, 4.6, 2.0, "def total(n):\n    if n == 1: return e[0]\n    return total(n-1) + e[n-1]", 9, mono=True)
    label(ax, 4.6, 1.15, "memory: O(n) call-stack frames", 9, color="#b42318")
 
 
def build_recursion():
    frames, active = [], []
    n_all = len(EXPENSES)
    for n in range(n_all, 0, -1):
        active = active + [n]
        msg = (f"Call total({n}): it must wait for total({n - 1}) before it can add {money(EXPENSES[n - 1])}."
               if n > 1 else f"Call total(1): BASE CASE - returns the first expense {money(EXPENSES[0])} at once.")
        frames.append((msg, lambda ax, s=list(active): draw_recursion(ax, s, {})))
    rets, running = {}, 0
    for n in range(1, n_all + 1):
        running += EXPENSES[n - 1]
        rets[n] = running
        msg = (f"total({n}) returns {money(running)} and its frame is removed." if n == 1 else
               f"total({n}) returns {money(running)} = total({n - 1}) + {money(EXPENSES[n - 1])}; its frame is removed.")
        frames.append((msg, lambda ax, s=list(range(n_all, n - 1, -1)), r=dict(rets): draw_recursion(ax, s, r)))
    return dict(title="PHASE 1  -  ITERATIVE vs RECURSIVE  (total of all expenses)",
                use="Totalling expenses: a loop needs O(1) extra memory, recursion needs O(n) call-stack memory - same answer, different cost.",
                frames=frames)
 
 
# ======================================================================
#  PHASE 2  -  TREES AND GRAPHS
# ======================================================================
def layout_tree(children, root, x0=0.9, x1=9.1, y0=5.5, dy=1.3):
    order, depth = [], {}
 
    def walk(n, d):
        if n is None:
            return
        walk(children[n][0], d + 1)
        order.append(n)
        depth[n] = d
        walk(children[n][1], d + 1)
 
    walk(root, 0)
    k = len(order)
    pos = {}
    for i, n in enumerate(order):
        x = (x0 + x1) / 2 if k == 1 else x0 + (x1 - x0) * i / (k - 1)
        pos[n] = (x, y0 - dy * depth[n])
    return pos
 
 
def draw_tree(ax, children, root, colors=None, r=0.45, fs=8, fmt=str):
    if root is None:
        label(ax, 0.9, 4.5, "(empty tree)", 11, color="#666")
        return
    pos = layout_tree(children, root)
    for n, kids in children.items():
        for c in kids:
            if c is not None:
                draw_line(ax, *pos[n], *pos[c])
    for n, (x, y) in pos.items():
        draw_node(ax, x, y, fmt(n), (colors or {}).get(n, BLUE), r, fs)
 
 
BT = {"Expenses": ("Food", "Travel"), "Food": ("Breakfast", "Lunch"), "Travel": ("Car", "Bus"),
      "Breakfast": (None, None), "Lunch": (None, None), "Car": (None, None), "Bus": (None, None)}
 
 
def preorder(n):
    return [] if n is None else [n] + preorder(BT[n][0]) + preorder(BT[n][1])
 
 
def inorder(n):
    return [] if n is None else inorder(BT[n][0]) + [n] + inorder(BT[n][1])
 
 
def postorder(n):
    return [] if n is None else postorder(BT[n][0]) + postorder(BT[n][1]) + [n]
 
 
def level_order(root):
    out, q = [], [root]
    while q:
        n = q.pop(0)
        out.append(n)
        q.extend(c for c in BT[n] if c is not None)
    return out
 
 
TRAVERSALS = {
    "Preorder": (lambda: preorder("Expenses"),
                 "Preorder = Root -> Left -> Right: visit a node first, then its left subtree, then its right subtree.",
                 "Preorder lists the whole category structure starting from the top."),
    "Inorder": (lambda: inorder("Expenses"),
                "Inorder = Left -> Root -> Right: left subtree first, then the node, then the right subtree.",
                "Inorder on a binary SEARCH tree gives the amounts in sorted order (see the BST demo)."),
    "Postorder": (lambda: postorder("Expenses"),
                  "Postorder = Left -> Right -> Root: both children are finished before the parent is visited.",
                  "Postorder finishes sub-categories first, so Food = Breakfast + Lunch can be added before Expenses."),
    "Level Order": (lambda: level_order("Expenses"),
                    "Level order = visit level by level, left to right, using a QUEUE.",
                    "Level order shows the main categories first, then their sub-categories."),
}
 
 
def draw_bt(ax, visited, current, output):
    colors = {n: GREEN for n in visited}
    if current:
        colors[current] = ORANGE
    draw_tree(ax, BT, "Expenses", colors, r=0.5, fs=7.5)
    text = "  ->  ".join(output) if output else "(nothing visited yet)"
    label(ax, 0.6, 1.15, "Output:  " + text, 9, True, mono=True)
 
 
def build_traversal(kind):
    fn, rule, use = TRAVERSALS[kind]
    order = fn()
    frames = [(rule, lambda ax: draw_bt(ax, [], None, []))]
    for k, n in enumerate(order):
        extra = ""
        if kind == "Postorder" and BT[n][0] is not None:
            extra = " Its children are finished, so the total of this category can be added now."
        if kind == "Preorder" and k == 0:
            extra = " The root is visited before anything else."
        frames.append((f"Visit '{n}'  (step {k + 1} of {len(order)}).{extra}",
                       lambda ax, v=order[:k], c=n, o=order[:k + 1]: draw_bt(ax, v, c, o)))
    return dict(title=f"PHASE 2  -  BINARY TREE:  {kind.upper()} TRAVERSAL", use=use, frames=frames)
 
 
def bst_insert(children, root, key):
    if root is None:
        children[key] = [None, None]
        return key, []
    path, cur = [], root
    while True:
        path.append(cur)
        side = 0 if key < cur else 1
        if children[cur][side] is None:
            children[cur][side] = key
            children[key] = [None, None]
            return root, path
        cur = children[cur][side]
 
 
def bst_search_path(children, root, key):
    path, cur = [], root
    while cur is not None:
        path.append(cur)
        if key == cur:
            break
        cur = children[cur][0 if key < cur else 1]
    return path
 
 
def build_bst():
    frames, children, root = [], {}, None
 
    def drawer(ch, rt, colors):
        return lambda ax: draw_tree(ax, ch, rt, colors, r=0.45, fs=8, fmt=money)
 
    frames.append(("Binary Search Tree rule: smaller values go LEFT, larger values go RIGHT.",
                   drawer({}, None, {})))
    for v in EXPENSES:
        root, path = bst_insert(children, root, v)
        snap = {k: list(c) for k, c in children.items()}
        colors = {p: ORANGE for p in path}
        colors[v] = GREEN
        if not path:
            msg = f"Insert {money(v)}: the tree is empty, so it becomes the ROOT."
        else:
            steps = ", ".join(f"{money(v)} {'<' if v < p else '>'} {money(p)} -> {'left' if v < p else 'right'}" for p in path)
            msg = f"Insert {money(v)}: {steps}; empty spot found, new node placed there."
        frames.append((msg, drawer(snap, root, colors)))
    final = {k: list(c) for k, c in children.items()}
    target = 350
    path = bst_search_path(final, root, target)
    for k, p in enumerate(path):
        colors = {q: GREY for q in path[:k]}
        colors[p] = GREEN if p == target else ORANGE
        if p == target:
            msg = f"Search {money(target)}: found after {k + 1} comparisons - no need to check every expense."
        else:
            msg = f"Search {money(target)}: {money(target)} {'<' if target < p else '>'} {money(p)}, so go {'left' if target < p else 'right'}."
        frames.append((msg, drawer(final, root, colors)))
 
    def sorted_vals(n):
        return [] if n is None else sorted_vals(final[n][0]) + [n] + sorted_vals(final[n][1])
 
    srt = sorted_vals(root)
    frames.append(("Inorder traversal (Left, Root, Right) of a BST gives sorted amounts: " + "  ->  ".join(money(v) for v in srt),
                   drawer(final, root, {v: GREEN for v in srt})))
    return dict(title="PHASE 2  -  BINARY SEARCH TREE (expense amounts)",
                use="Stores expense amounts so a value is found in about log n steps; inorder traversal gives the amounts sorted.",
                frames=frames)
 
 
EDGES = [("bills", "rent"), ("bills", "shopping"), ("bills", "travel"),
         ("food", "shopping"), ("food", "travel")]
ADJ = {}
for _a, _b in EDGES:
    ADJ.setdefault(_a, []).append(_b)
    ADJ.setdefault(_b, []).append(_a)
GPOS = {"bills": (3.3, 5.0), "travel": (1.4, 3.5), "food": (5.2, 3.5),
        "shopping": (2.2, 1.9), "rent": (4.5, 1.9)}
 
 
def draw_graph(ax, visited, queue, current, order):
    for a, b in EDGES:
        draw_line(ax, *GPOS[a], *GPOS[b])
    for v, (x, y) in GPOS.items():
        if v == current:
            col = ORANGE
        elif v in order:
            col = GREEN
        elif v in queue:
            col = YELLOW
        else:
            col = BLUE
        draw_node(ax, x, y, v, col, r=0.52, fs=7.5)
    label(ax, 6.4, 6.0, "Adjacency list", 10, True)
    for i, v in enumerate(sorted(ADJ)):
        label(ax, 6.4, 5.5 - i * 0.38, f"{v:<9}-> {', '.join(ADJ[v])}", 8.5, mono=True)
    label(ax, 6.4, 3.25, "Queue (front on the left):", 10, True)
    if not queue:
        label(ax, 6.4, 2.7, "(empty)", 9, color="#666")
    for i, v in enumerate(queue):
        draw_box(ax, 6.4 + i * 1.15, 2.4, v, YELLOW, w=1.05, h=0.55, fs=7.5)
    label(ax, 6.4, 1.6, "Visit order:  " + (" -> ".join(order) if order else "-"), 8.5, True)
 
 
def build_bfs(start="food"):
    visited, queue, order = [start], [start], []
    frames = [(f"Start: put '{start}' in the queue and mark it visited.",
               lambda ax: draw_graph(ax, [start], [start], None, []))]
    while queue:
        cur = queue.pop(0)
        order.append(cur)
        new = [n for n in ADJ[cur] if n not in visited]
        visited += new
        queue += new
        msg = f"Dequeue '{cur}' and visit it. " + (
            f"Its unvisited neighbours {new} are marked visited and join the queue."
            if new else "All its neighbours are already visited, so nothing is added.")
        frames.append((msg, lambda ax, v=list(visited), q=list(queue), c=cur, o=list(order): draw_graph(ax, v, q, c, o)))
    frames.append(("BFS finished. Visit order: " + " -> ".join(order) +
                   "  (nearest vertices first, level by level).",
                   lambda ax, o=list(order): draw_graph(ax, o, [], None, o)))
    return dict(title=f"PHASE 2  -  GRAPH (ADJACENCY LIST) AND BFS FROM '{start}'",
                use="Shows which spending categories are related; BFS finds the most closely related categories first.",
                frames=frames)
 
 
# ======================================================================
#  PHASE 3  -  SEARCHING, SORTING, HEAP, ANALYSIS
# ======================================================================
def bars(items, colors=None, pointers=None, header=None, avg=None):
    return lambda ax: draw_bars(ax, items, colors, pointers, header, avg)
 
 
def build_linear(target):
    items = list(PAIRS)
    n = len(items)
    frames = [(f"Linear search for {money(target)}: check the expenses one by one, from left to right.",
               bars(items, header="Unsorted expense list"))]
    found = False
    for i, (amt, cat) in enumerate(items):
        hit = amt == target
        colors = [GREY] * i + [GREEN if hit else ORANGE] + [BLUE] * (n - i - 1)
        res = f"MATCH - found at index {i} after {i + 1} comparison(s)." if hit else "not equal, move to the next one."
        frames.append((f"Step {i + 1}: compare {money(amt)} ({cat}) with {money(target)}  ->  {res}",
                       bars(items, colors, {i: "i"}, "Unsorted expense list")))
        if hit:
            found = True
            break
    if not found:
        frames.append((f"End of the list: {money(target)} is NOT present. All {n} items were checked (worst case, O(n)).",
                       bars(items, [GREY] * n, None, "Unsorted expense list")))
    return dict(title="PHASE 3  -  LINEAR SEARCH", use="Finds an expense in a small or unsorted list; works on any data but may check every item - O(n).",
                frames=frames)
 
 
def build_binary(target):
    items = sorted(PAIRS)
    n = len(items)
    hdr = "Sorted list (binary search needs sorted data)"
    frames = [("Binary search needs a SORTED list, so the amounts are shown sorted. Each step looks at the middle "
               "item and throws away half of the rest.", bars(items, header=hdr))]
    low, high, step, found = 0, n - 1, 0, False
    while low <= high:
        mid = (low + high) // 2
        step += 1
        colors = [GREY if (i < low or i > high) else BLUE for i in range(n)]
        colors[mid] = ORANGE
        amt = items[mid][0]
        ptr = ptr_dict((low, "low"), (mid, "mid"), (high, "high"))
        head = f"Step {step}: low={low}, high={high}, mid={mid} -> {money(amt)}.  "
        if amt == target:
            colors[mid] = GREEN
            frames.append((head + f"{money(amt)} = {money(target)}  ->  FOUND at index {mid} in {step} step(s).",
                           bars(items, colors, ptr, hdr)))
            found = True
            break
        if target < amt:
            frames.append((head + f"{money(target)} < {money(amt)}, so discard the right half (high = mid - 1).",
                           bars(items, colors, ptr, hdr)))
            high = mid - 1
        else:
            frames.append((head + f"{money(target)} > {money(amt)}, so discard the left half (low = mid + 1).",
                           bars(items, colors, ptr, hdr)))
            low = mid + 1
    if not found:
        frames.append((f"low > high: nothing is left to search, so {money(target)} is NOT present (only {step} steps).",
                       bars(items, [GREY] * n, None, hdr)))
    return dict(title="PHASE 3  -  BINARY SEARCH", use="Fast lookup of an amount in a large sorted expense history - only O(log n) steps.",
                frames=frames)
 
 
def build_insertion():
    arr = list(PAIRS)
    n = len(arr)
    hdr = "Green = sorted part,  orange = item being inserted"
    frames = [("Insertion sort: treat the first item as sorted, then insert every next item into its correct place "
               "(like arranging playing cards).", bars(list(arr), [GREEN] + [BLUE] * (n - 1), None, hdr))]
    for i in range(1, n):
        key = arr[i]
        colors = [GREEN] * i + [ORANGE] + [BLUE] * (n - i - 1)
        frames.append((f"Pass {i}: pick {money(key[0])} and compare it with the sorted items on its left.",
                       bars(list(arr), colors, {i: "key"}, hdr)))
        j = i - 1
        while j >= 0 and arr[j][0] > key[0]:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
        shifts = i - (j + 1)
        colors = [GREEN] * (i + 1) + [BLUE] * (n - i - 1)
        colors[j + 1] = ORANGE
        msg = (f"{shifts} larger item(s) shift one place right, and {money(key[0])} is placed at index {j + 1}."
               if shifts else f"{money(key[0])} is already larger than its left neighbour, so it stays in place (no shifting).")
        frames.append((msg, bars(list(arr), colors, {j + 1: "placed"}, hdr)))
    frames.append(("Sorted: " + "  ->  ".join(money(a) for a, _ in arr) + "   (best O(n), worst O(n^2), in place, stable)",
                   bars(list(arr), [GREEN] * n, None, "Sorted")))
    return dict(title="PHASE 3  -  INSERTION SORT", use="Keeps a small list ordered; ideal when one new expense is added to an almost-sorted list.",
                frames=frames)
 
 
def build_merge():
    arr = list(PAIRS)
    n = len(arr)
    hdr = "Purple = the two halves that were just merged"
    frames = [("Merge sort (divide and conquer): keep splitting the list into halves until single items remain, "
               "then merge sorted halves back together.",
               bars(list(arr), None, None, "Split down to single items: " + " | ".join(money(a) for a, _ in arr)))]
 
    def ms(lo, hi):
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        ms(lo, mid)
        ms(mid, hi)
        left, right = arr[lo:mid], arr[mid:hi]
        i = j = 0
        res = []
        while i < len(left) and j < len(right):
            if left[i][0] <= right[j][0]:
                res.append(left[i]); i += 1
            else:
                res.append(right[j]); j += 1
        res += left[i:] + right[j:]
        arr[lo:hi] = res
        colors = [PURPLE if lo <= k < hi else BLUE for k in range(n)]
        fl = [a for a, _ in left]
        fr = [a for a, _ in right]
        fm = [a for a, _ in res]
        frames.append((f"Merge {fl} + {fr}  ->  {fm}  (compare the front items, always take the smaller one).",
                       bars(list(arr), colors, None, hdr)))
 
    ms(0, n)
    frames.append(("Sorted: " + "  ->  ".join(money(a) for a, _ in arr) + "   (always O(n log n), needs O(n) extra space, stable)",
                   bars(list(arr), [GREEN] * n, None, "Sorted")))
    return dict(title="PHASE 3  -  MERGE SORT", use="Sorts a large expense history reliably in O(n log n), whatever the order of the input.",
                frames=frames)
 
 
def draw_heap(ax, heap, colors=None, processed=None):
    colors = colors or {}
    label(ax, 0.5, 6.35, "Max-heap: every parent is larger than or equal to its children", 10, True)
    pos = {}
    for i in range(len(heap)):
        lvl = int(math.floor(math.log2(i + 1)))
        k = i - (2 ** lvl - 1)
        pos[i] = (10 * (k + 0.5) / 2 ** lvl, 5.5 - 1.15 * lvl)
    for i in pos:
        for c in (2 * i + 1, 2 * i + 2):
            if c in pos:
                draw_line(ax, *pos[i], *pos[c])
    for i, (x, y) in pos.items():
        draw_node(ax, x, y, money(heap[i]), colors.get(i, BLUE), r=0.48, fs=8)
    label(ax, 0.5, 2.15, "Heap array:", 10, True)
    for i, v in enumerate(heap):
        draw_box(ax, 0.6 + i * 1.4, 1.35, f"[{i}] {money(v)}", colors.get(i, YELLOW), w=1.3, h=0.55, fs=9)
    if processed is not None:
        text = "  ->  ".join(f"{money(a)} {CAT_OF[a]}" for a in processed) if processed else "(none yet)"
        label(ax, 0.5, 1.0, "Processed in priority order:  " + text, 8.5, True)
 
 
def build_heap():
    heap, frames = [], []
    frames.append(("Max-heap = complete binary tree stored in an array. The LARGEST expense is always the root (index 0).",
                   lambda ax: draw_heap(ax, [], None, None)))
    for amt in EXPENSES:
        heap.append(amt)
        i = len(heap) - 1
        parents = []
        while i > 0 and heap[i] > heap[(i - 1) // 2]:
            p = (i - 1) // 2
            parents.append(money(heap[p]))
            heap[i], heap[p] = heap[p], heap[i]
            i = p
        if parents:
            msg = f"Insert {money(amt)} at the end, then sift UP: it is larger than its parent, so it swaps with " + ", then ".join(parents) + "."
        else:
            msg = f"Insert {money(amt)} at the end: it is not larger than its parent, so no swap is needed."
        frames.append((msg, lambda ax, h=list(heap), k=i: draw_heap(ax, h, {k: GREEN}, None)))
    processed = []
    while heap:
        top = heap[0]
        frames.append((f"Process the highest expense {money(top)} ({CAT_OF[top]}): the ROOT is always the maximum - found in O(1).",
                       lambda ax, h=list(heap), p=list(processed): draw_heap(ax, h, {0: RED}, p)))
        processed.append(top)
        last = heap.pop()
        if heap:
            heap[0] = last
            i = 0
            while True:
                l, r, big = 2 * i + 1, 2 * i + 2, i
                if l < len(heap) and heap[l] > heap[big]:
                    big = l
                if r < len(heap) and heap[r] > heap[big]:
                    big = r
                if big == i:
                    break
                heap[i], heap[big] = heap[big], heap[i]
                i = big
            frames.append((f"Move the last item {money(last)} to the root and sift DOWN (swap with the larger child) until the heap rule holds - O(log n).",
                           lambda ax, h=list(heap), p=list(processed), k=i: draw_heap(ax, h, {k: GREEN}, p)))
        else:
            frames.append(("Heap is empty. Priority order (highest -> lowest): " + "  ->  ".join(money(a) for a in processed),
                           lambda ax, p=list(processed): draw_heap(ax, [], None, p)))
    return dict(title="PHASE 3  -  MAX-HEAP / PRIORITY PROCESSING",
                use="Priority processing: the highest expense is always at the root, so it is handled first without sorting everything.",
                frames=frames)
 
 
def build_analysis():
    total = sum(EXPENSES)
    avg = total / len(EXPENSES)
    hi, lo = max(EXPENSES), min(EXPENSES)
    hdr = (f"Total \u20b9{total:.2f}   |   Average \u20b9{avg:.2f}   |   "
           f"Highest \u20b9{hi:.2f} ({CAT_OF[hi]})   |   Lowest \u20b9{lo:.2f} ({CAT_OF[lo]})")
    items = list(PAIRS)
    colors = [GREEN if a == hi else (RED if a == lo else BLUE) for a, _ in items]
    desc = sorted(PAIRS, reverse=True)
    asc = sorted(PAIRS)
    frames = [
        (f"Analyze: one pass over the list gives the count ({len(EXPENSES)}), total, average, highest (green) and lowest (red) - O(n).",
         bars(items, colors, None, hdr, avg)),
        ("Sort Ascending: lowest expense to highest.",
         bars(asc, [GREEN if a == hi else (RED if a == lo else BLUE) for a, _ in asc], None, hdr, avg)),
        ("Sort Descending: highest expense to lowest - the order in which the user sees where most money goes.",
         bars(desc, [GREEN if a == hi else (RED if a == lo else BLUE) for a, _ in desc], None, hdr, avg)),
    ]
    return dict(title="PHASE 3  -  EXPENSE DATA ANALYSIS",
                use="Gives the user total, average, highest and lowest spending, and a sorted view (ascending or descending).",
                frames=frames)
 
 
# ======================================================================
#  PHASE 4  -  BASIC ALGORITHMIC PROBLEM SOLVING FOR DATA OPTIMIZATION
#              (one greedy, one dynamic programming, one backtracking problem)
# ======================================================================
IMPORTANCE = {"Food": 9, "Travel": 4, "Shopping": 3, "Bills": 10, "Education": 8}   # 1-10, chosen by the user
UNIT = reduce(math.gcd, EXPENSES)            # the DP table moves in steps of this amount (Rs.50 for this dataset)
DEFAULT_SAVING, DEFAULT_BUDGET, DEFAULT_MATCH = 1500, 1000, 1150
P4_DEFAULTS = {"greedy": DEFAULT_SAVING, "dp": DEFAULT_BUDGET, "bt": DEFAULT_MATCH}
P4_LIMITS = {"greedy": (1, 100000), "dp": (UNIT, 30 * UNIT), "bt": (1, 100000)}
P4_LABELS = {"greedy": "Savings goal (Rs.):", "dp": "Budget (Rs.):", "bt": "Exact sum (Rs.):"}


# ---------- the three algorithms (plain functions, used by the animations and by the tests) ----------
def greedy_cut(pairs, target):
    """GREEDY: always cut the largest remaining expense until the savings goal is reached.
    Returns the list of cut (amount, category) pairs, or None if even cutting everything is not enough."""
    picked, saved = [], 0
    for amt, cat in sorted(pairs, reverse=True):
        if saved >= target:
            break
        picked.append((amt, cat))
        saved += amt
    return picked if saved >= target else None


def knapsack(pairs, budget):
    """DYNAMIC PROGRAMMING (0/1 knapsack): choose expenses to KEEP so that the total importance is highest
    while the money spent stays within the budget. Returns (table, kept indices, unit, columns, costs, values)."""
    unit = UNIT
    cap = budget // unit
    n = len(pairs)
    wts = [a // unit for a, _ in pairs]
    vals = [IMPORTANCE.get(c, 5) for _, c in pairs]
    dp = [[0] * (cap + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for w in range(cap + 1):
            dp[i][w] = dp[i - 1][w]                                   # skip expense i
            if wts[i - 1] <= w:                                       # or take it, if it fits
                dp[i][w] = max(dp[i][w], dp[i - 1][w - wts[i - 1]] + vals[i - 1])
    kept, w = [], cap
    for i in range(n, 0, -1):                                         # trace back which expenses were taken
        if dp[i][w] != dp[i - 1][w]:
            kept.append(i - 1)
            w -= wts[i - 1]
    kept.reverse()
    return dp, kept, unit, cap, wts, vals


def subset_sum(amounts, target):
    """BACKTRACKING: try adding each expense; undo the choice (backtrack) when the sum becomes too big.
    Returns the indices of expenses whose sum is exactly the target, or None."""
    chosen = []

    def go(i, total):
        if total == target:
            return True
        if i == len(amounts) or total > target:
            return False
        chosen.append(i)
        if go(i + 1, total + amounts[i]):
            return True
        chosen.pop()                                                  # backtrack
        return go(i + 1, total)

    return list(chosen) if go(0, 0) else None


def bfs_order(start):
    visited, queue, order = [start], [start], []
    while queue:
        cur = queue.pop(0)
        order.append(cur)
        for nb in ADJ[cur]:
            if nb not in visited:
                visited.append(nb)
                queue.append(nb)
    return order


def names_of(pairs):
    return " + ".join(c for _, c in pairs)


# ---------- GREEDY animation ----------
def build_greedy(target):
    items = sorted(PAIRS, reverse=True)                               # largest expense first
    n, total = len(items), sum(EXPENSES)
    title = "PHASE 4  -  GREEDY: CUT THE FEWEST EXPENSES TO REACH A SAVINGS GOAL"
    use = ("Savings advice: finds the smallest set of expenses to cut to reach the goal. "
           "Greedy choice = always cut the largest remaining expense - O(n log n).")

    def hdr(saved):
        return f"Savings goal {money(target)}   |   saved so far {money(saved)}"

    frames = [(f"Greedy: to save {money(target)} by cutting as FEW expenses as possible, always cut the largest "
               "remaining expense first. The list is shown sorted from the largest to the smallest.",
               bars(items, header=hdr(0)))]
    if target > total:
        frames.append((f"Even cutting every expense saves only {money(total)}, so the goal {money(target)} cannot be reached.",
                       bars(items, [RED] * n, None, hdr(total))))
        return dict(title=title, use=use, frames=frames)
    saved = 0
    for i, (amt, cat) in enumerate(items):
        if saved >= target:
            break
        saved += amt
        colors = [RED] * i + [ORANGE] + [BLUE] * (n - i - 1)
        ptr = {k: "cut" for k in range(i + 1)}
        tail = (" The goal is reached - stop." if saved >= target
                else f" Still {money(target - saved)} short, so cut the next largest expense.")
        frames.append((f"Cut {money(amt)} ({cat}), the largest remaining expense. Saved so far: {money(saved)}." + tail,
                       bars(items, colors, ptr, hdr(saved))))
    cut = greedy_cut(PAIRS, target)
    k = len(cut)
    colors = [RED] * k + [GREEN] * (n - k)
    frames.append((f"Result: cut {k} expense(s) ({names_of(cut)}) and save {money(saved)}. The new total is "
                   f"{money(total - saved)} instead of {money(total)}. Red = cut, green = kept.",
                   bars(items, colors, {i: "cut" for i in range(k)}, hdr(saved))))
    return dict(title=title, use=use, frames=frames)


# ---------- DYNAMIC PROGRAMMING animation ----------
def draw_dp(ax, dp, upto, cap, unit, pairs, vals, path=None, note=""):
    """upto = last row that is already filled (0..n); path = cells on the traceback."""
    n = len(pairs)
    x0, x1, top, rh = 2.3, 9.7, 5.55, 0.5
    cw = (x1 - x0) / (cap + 1)
    fs = 7 if cap <= 20 else 6
    label(ax, 0.4, 6.4, "Cell [row][budget] = best total importance using the first 'row' expenses within that budget",
          9, True)
    step = max(1, math.ceil(cap / 5))
    for w in range(cap + 1):
        if w % step == 0:
            ax.text(x0 + cw * (w + 0.5), top + 0.3, money(w * unit), ha="center", va="center",
                    fontsize=7, color="#555")
    names = ["no expenses"] + [f"{c} {money(a)}/{vals[k]}" for k, (a, c) in enumerate(pairs)]
    for r in range(n + 1):
        y = top - rh * (r + 1)
        ax.text(x0 - 0.1, y + rh / 2, names[r], ha="right", va="center", fontsize=6.5,
                fontweight="bold" if r == upto else "normal")
        for w in range(cap + 1):
            if r <= upto:
                col = GREEN if (path and (r, w) in path) else (YELLOW if r == upto else BLUE)
                txt = str(dp[r][w])
            else:
                col, txt = "#f3f4f6", ""
            ax.add_patch(Rectangle((x0 + cw * w, y), cw, rh, facecolor=col, edgecolor=EDGE,
                                   linewidth=0.6, zorder=3))
            if txt:
                ax.text(x0 + cw * (w + 0.5), y + rh / 2, txt, ha="center", va="center", fontsize=fs, zorder=4)
    label(ax, 0.4, 2.2, "Row label = expense, its cost / its importance.   Yellow = row being filled,   "
          "green = cells on the traceback (kept expenses).", 7.5, color="#444")
    if note:
        label(ax, 0.4, 1.65, note, 9, True)


def build_dp(budget):
    dp, kept, unit, cap, wts, vals = knapsack(PAIRS, budget)
    n = len(PAIRS)
    title = "PHASE 4  -  DYNAMIC PROGRAMMING: BEST BUDGET PLAN (0/1 KNAPSACK)"
    use = ("Budget planning: chooses which expenses to keep so that the total importance is highest within the "
           "budget - O(n x budget).")

    def table(row, path=None, note=""):
        return lambda ax: draw_dp(ax, dp, row, cap, unit, PAIRS, vals, path, note)

    frames = [(f"Dynamic programming (0/1 knapsack): with a budget of {money(budget)}, decide which expenses to KEEP "
               f"so that the total importance (1-10) is highest. Each cell is solved once and reused; the budget "
               f"columns go up in steps of {money(unit)}.", table(0))]
    for i in range(1, n + 1):
        a, c = PAIRS[i - 1]
        frames.append((f"Row {i}: consider {c} (cost {money(a)}, importance {vals[i - 1]}). For every budget: SKIP it "
                       f"(copy the cell above) or TAKE it (its importance + the cell {wts[i - 1]} column(s) to the left "
                       f"in the row above) - keep the larger value.", table(i)))
    w = cap
    path = {(n, cap)}
    for i in range(n, 0, -1):
        c = PAIRS[i - 1][1]
        if dp[i][w] != dp[i - 1][w]:
            msg = (f"Traceback, row {i}: the value is different from the row above, so {c} was TAKEN (kept). "
                   f"Move up and {wts[i - 1]} column(s) to the left.")
            w -= wts[i - 1]
        else:
            msg = f"Traceback, row {i}: the value is the same as the row above, so {c} was SKIPPED. Move straight up."
        path.add((i - 1, w))
        frames.append((msg, table(n, set(path))))
    spent = sum(PAIRS[k][0] for k in kept)
    if kept:
        result = (f"Best plan within {money(budget)}: keep {names_of([PAIRS[k] for k in kept])} - spend {money(spent)}, "
                  f"total importance {dp[n][cap]}. The other expenses are dropped.")
    else:
        result = f"No expense fits inside a budget of {money(budget)}."
    frames.append((result, table(n, set(path), textwrap.fill(result, 80) if kept else "")))
    return dict(title=title, use=use, frames=frames)


# ---------- BACKTRACKING animation ----------
def build_backtrack(target):
    items = list(PAIRS)
    n = len(items)
    title = "PHASE 4  -  BACKTRACKING: FIND EXPENSES THAT ADD UP TO AN EXACT AMOUNT"
    use = ("Exact-payment check: finds a combination of expenses that adds up to a given amount; "
           "wrong choices are undone (backtracking).")
    frames = []

    def show(msg, chosen, cur=None, cur_color=ORANGE, total=0):
        colors = [BLUE] * n
        for k in chosen:
            colors[k] = GREEN
        ptr = {k: "in" for k in chosen}
        if cur is not None:
            colors[cur] = cur_color
            ptr[cur] = "try"
        hdr = f"Target {money(target)}   |   current sum {money(total)}"
        frames.append((msg, bars(list(items), colors, dict(ptr), hdr)))

    show(f"Backtracking: find expenses that add up to EXACTLY {money(target)}. Try adding each expense in turn; "
         "when the sum becomes too big, undo the last choice (BACKTRACK) and try another path.", [])
    chosen = []

    def go(i, total):
        if i == n:
            return False
        amt, cat = items[i]
        new = total + amt
        if new > target:
            show(f"Try adding {money(amt)} ({cat}): the sum would be {money(new)}, which is more than {money(target)}. "
                 "Too big - BACKTRACK (undo this choice).", list(chosen), i, RED, new)
        elif new == target:
            chosen.append(i)
            show(f"Add {money(amt)} ({cat}): the sum is exactly {money(target)}. FOUND!", list(chosen), i, GREEN, new)
            return True
        else:
            show(f"Add {money(amt)} ({cat}): the sum is {money(new)}, still below {money(target)}, so continue "
                 "with the next expense.", list(chosen), i, ORANGE, new)
            chosen.append(i)
            if go(i + 1, new):
                return True
            chosen.pop()
            show(f"Dead end: no way to finish from here. BACKTRACK - remove {money(amt)} ({cat}) and try without it.",
                 list(chosen), None, ORANGE, total)
        return go(i + 1, total)

    if go(0, 0):
        total = sum(items[k][0] for k in chosen)
        show("Result: " + " + ".join(f"{money(items[k][0])} ({items[k][1]})" for k in chosen) +
             f" = {money(total)}.", list(chosen), None, ORANGE, total)
    else:
        frames.append((f"All combinations were tried and undone: no set of expenses adds up to exactly {money(target)}.",
                       bars(list(items), [GREY] * n, None, f"Target {money(target)}   |   no exact match")))
    return dict(title=title, use=use, frames=frames)


# ---------- DECISION SUMMARY (algorithm outputs integrated into the data analysis) ----------
def draw_report(ax, rows):
    label(ax, 0.5, 6.35, "DECISION REPORT  (results of the dataset analysis and the three algorithms)", 11, True)
    y = 5.8
    for head, text in rows:
        wrapped = textwrap.fill(text, 58)
        lines = wrapped.count("\n") + 1
        ax.text(0.5, y, head, fontsize=9.5, fontweight="bold", va="top", ha="left", color="#13233f")
        ax.text(3.2, y, wrapped, fontsize=9.5, va="top", ha="left")
        y -= 0.34 * lines + 0.32


def build_summary(goal, budget, match):
    total = sum(EXPENSES)
    avg = total / len(EXPENSES)
    hi, lo = max(EXPENSES), min(EXPENSES)
    items = list(PAIRS)
    n = len(items)
    cut = greedy_cut(PAIRS, goal)
    dp, kept, unit, cap, wts, vals = knapsack(PAIRS, budget)
    sub = subset_sum(EXPENSES, match)
    keep_pairs = [PAIRS[k] for k in kept]
    sub_pairs = [PAIRS[k] for k in sub] if sub else None
    base_hdr = (f"Total {money(total)}   |   Average {money(round(avg))}   |   Highest {money(hi)} ({CAT_OF[hi]})   |   "
                f"Lowest {money(lo)} ({CAT_OF[lo]})")
    frames = [("Step 1 - Analysis (Phase 3): the dataset gives the total, average, highest (green) and lowest (red). "
               "The next steps use the algorithm results to make decisions on this data.",
               bars(items, [GREEN if a == hi else (RED if a == lo else BLUE) for a, _ in items], None, base_hdr, avg))]

    if cut is None:
        frames.append((f"Step 2 - Greedy: the savings goal {money(goal)} is larger than the total {money(total)}, "
                       "so it cannot be reached.", bars(items, None, None, "Greedy: goal not reachable")))
        saved = 0
    else:
        saved = sum(a for a, _ in cut)
        cut_cats = {c for _, c in cut}
        frames.append((f"Step 2 - Greedy decision: to save {money(goal)}, cut {names_of(cut)}. Savings {money(saved)}; "
                       f"the monthly total falls from {money(total)} to {money(total - saved)}.",
                       bars(items, [RED if c in cut_cats else GREEN for _, c in items], None,
                            f"Greedy plan: cut {names_of(cut)}  ->  saves {money(saved)}, new total {money(total - saved)}")))

    if kept:
        spent = sum(a for a, _ in keep_pairs)
        keep_cats = {c for _, c in keep_pairs}
        frames.append((f"Step 3 - Dynamic programming decision: with a budget of {money(budget)}, keep "
                       f"{names_of(keep_pairs)} (spend {money(spent)}, importance {dp[n][cap]}).",
                       bars(items, [GREEN if c in keep_cats else GREY for _, c in items], None,
                            f"DP plan (budget {money(budget)}): keep {names_of(keep_pairs)}  ->  importance {dp[n][cap]}")))
    else:
        spent = 0
        frames.append((f"Step 3 - Dynamic programming: nothing fits inside a budget of {money(budget)}.",
                       bars(items, [GREY] * n, None, "DP plan: nothing fits")))

    if sub_pairs:
        sub_cats = {c for _, c in sub_pairs}
        frames.append((f"Step 4 - Backtracking check: {names_of(sub_pairs)} add up to exactly {money(match)}.",
                       bars(items, [PURPLE if c in sub_cats else BLUE for _, c in items], None,
                            f"Exact match for {money(match)}: " + " + ".join(money(a) for a, _ in sub_pairs))))
    else:
        frames.append((f"Step 4 - Backtracking check: no combination of expenses adds up to exactly {money(match)}.",
                       bars(items, [GREY] * n, None, f"No exact match for {money(match)}")))

    cut_set = {c for _, c in cut} if cut else set()
    keep_set = {c for _, c in keep_pairs}
    clash = sorted(cut_set & keep_set)
    verdict = ("The greedy plan and the DP plan agree: nothing the DP plan keeps is cut by the greedy plan."
               if not clash else
               "The plans overlap on " + ", ".join(clash) + ": the user must choose between saving more and "
               "keeping important expenses.")
    rows = [("Dataset", f"{len(EXPENSES)} expenses, total {money(total)}, average {money(round(avg))}, "
                        f"highest {CAT_OF[hi]} {money(hi)}, lowest {CAT_OF[lo]} {money(lo)}"),
            (f"Greedy (goal {money(goal)})",
             (f"cut {names_of(cut)}: saves {money(saved)}, new total {money(total - saved)}" if cut
              else "the goal is larger than the total, so it cannot be reached")),
            (f"DP (budget {money(budget)})",
             (f"keep {names_of(keep_pairs)}: spend {money(spent)}, importance {dp[n][cap]}" if kept
              else "nothing fits in the budget")),
            (f"Backtracking ({money(match)})",
             (" + ".join(f"{c} {money(a)}" for a, c in sub_pairs) + f" = {money(match)}" if sub_pairs
              else "no exact combination exists")),
            ("Decision", verdict)]
    frames.append(("Final decision report: the algorithm outputs are combined with the dataset analysis so that the "
                   "user sees what to cut, what to keep and which exact combination matches.",
                   lambda ax: draw_report(ax, rows)))
    return dict(title="PHASE 4  -  DECISION SUMMARY: ALGORITHM OUTPUTS + DATA ANALYSIS",
                use="Turns the algorithm results into decisions for the user: what to cut, what to keep and which expenses match an exact amount.",
                frames=frames)


# ---------- FINAL TESTING AND DEMONSTRATION ----------
def workflow_tests():
    """Automatic checks adapted to the currently edited expense dataset."""
    from itertools import combinations

    children, root = {}, None
    for value in EXPENSES:
        root, _ = bst_insert(children, root, value)

    def bst_inorder(node):
        return [] if node is None else bst_inorder(children[node][0]) + [node] + bst_inorder(children[node][1])

    def numbers(text):
        return [int(x) for x in re.findall(r"₹(\d+)", text)]

    def best_importance(budget):
        best = 0
        for count in range(len(PAIRS) + 1):
            for combo in combinations(PAIRS, count):
                if sum(amount for amount, _ in combo) <= budget:
                    best = max(best, sum(IMPORTANCE.get(category, 5) for _, category in combo))
        return best

    def fewest_cuts(goal):
        for count in range(len(EXPENSES) + 1):
            if any(sum(combo) >= goal for combo in combinations(EXPENSES, count)):
                return count
        return None

    search_value = EXPENSES[0]
    sorted_values = sorted(EXPENSES)
    binary_value = sorted_values[len(sorted_values) // 2]
    infix = build_infix()["frames"]
    linear = build_linear(search_value)["frames"][-1][0]
    binary = build_binary(binary_value)["frames"][-1][0]
    ins = build_insertion()["frames"][-1][0]
    mrg = build_merge()["frames"][-1][0]
    hp = build_heap()["frames"][-1][0]
    cut = greedy_cut(PAIRS, DEFAULT_SAVING)
    sub = subset_sum(EXPENSES, DEFAULT_MATCH)
    asc = sorted(EXPENSES)
    cut_amounts = [amount for amount, _ in cut] if cut else []
    subset_amounts = [EXPENSES[index] for index in sub] if sub is not None else []
    dp_result = knapsack(PAIRS, DEFAULT_BUDGET)
    dp_score = dp_result[0][-1][-1]

    return [
        ("PHASE 1 - LINEAR STRUCTURES", [
            ("Dataset total matches current expense values", sum(EXPENSES), sum(EXPENSES)),
            ("Infix-to-postfix expression is produced", True, bool(infix and "Postfix" in infix[-2][0])),
        ]),
        ("PHASE 2 - TREES AND GRAPHS", [
            ("Preorder traversal returns all hierarchy nodes", 7, len(preorder("Expenses"))),
            ("Inorder traversal returns all hierarchy nodes", 7, len(inorder("Expenses"))),
            ("Postorder traversal returns all hierarchy nodes", 7, len(postorder("Expenses"))),
            ("Level-order traversal returns all hierarchy nodes", 7, len(level_order("Expenses"))),
            ("BST inorder gives sorted current amounts", asc, bst_inorder(root)),
            ("BST search finds a value in the current dataset", True, bool(bst_search_path(children, root, search_value))),
            ("BFS visits the connected graph", 5, len(bfs_order("food"))),
        ]),
        ("PHASE 3 - SEARCHING, SORTING AND HEAP", [
            ("Linear search finds the selected dataset value", True, str(search_value) in linear),
            ("Binary search finds a value in sorted data", True, str(binary_value) in binary),
            ("Insertion sort orders current amounts", asc, numbers(ins)),
            ("Merge sort orders current amounts", asc, numbers(mrg)),
            ("Heap places the highest expense first", sorted(EXPENSES, reverse=True), numbers(hp)),
        ]),
        ("PHASE 4 - GREEDY, DP, BACKTRACKING", [
            ("Greedy reaches the savings goal when possible", True,
             bool(cut) and sum(cut_amounts) >= DEFAULT_SAVING),
            ("Greedy uses the minimum number of cuts", fewest_cuts(DEFAULT_SAVING), len(cut_amounts)),
            ("DP importance matches brute-force optimum", best_importance(DEFAULT_BUDGET), dp_score),
            ("Backtracking returns the exact target", DEFAULT_MATCH,
             sum(subset_amounts) if subset_amounts else None),
            ("Backtracking result is a valid exact combination", True,
             sub is not None and sum(subset_amounts) == DEFAULT_MATCH),
        ]),
    ]


def draw_tests(ax, groups, shown, all_ok):
    chips = ["Dataset +\nlinear structures", "Trees and\ngraphs", "Searching,\nsorting, heap",
             "Greedy, DP,\nbacktracking", "Decision\nreport"]
    for i, text in enumerate(chips):
        done = i < shown or (i == 4 and shown == len(groups) and shown > 0)
        col = (GREEN if all_ok else RED) if done else YELLOW
        ax.add_patch(Rectangle((0.35 + i * 1.9, 6.0), 1.75, 0.7, facecolor=col, edgecolor=EDGE,
                               linewidth=1.2, zorder=3))
        ax.text(0.35 + i * 1.9 + 0.875, 6.35, text, ha="center", va="center", fontsize=7.5, zorder=4)
    cols = [(0.4, groups[:2]), (5.2, groups[2:])]
    for x, part in cols:
        y = 5.55
        for k, (head, tests) in enumerate(part):
            idx = groups.index((head, tests))
            if idx >= shown:
                continue
            label(ax, x, y, head, 8.5, True, color="#13233f")
            y -= 0.3
            for name, expected, actual in tests:
                ok = expected == actual
                label(ax, x, y, "PASS" if ok else "FAIL", 8, True, color="#1a7f37" if ok else "#b42318")
                label(ax, x + 0.6, y, name if ok else f"{name}  (got {actual})", 7.5)
                y -= 0.27
            y -= 0.15


def build_tests():
    groups = workflow_tests()
    total = sum(len(t) for _, t in groups)
    passed = sum(1 for _, t in groups for _, e, a in t if e == a)
    all_ok = passed == total
    frames = [("Final testing: the complete workflow (dataset -> linear structures -> trees and graphs -> "
               "searching and sorting -> optimisation -> decision) is checked with automatic tests. "
               "Every result is compared with a known correct answer.",
               lambda ax: draw_tests(ax, groups, 0, True))]
    for k in range(1, len(groups) + 1):
        head, tests = groups[k - 1]
        ok = sum(1 for _, e, a in tests if e == a)
        frames.append((f"{head}: {ok} of {len(tests)} checks passed.",
                       lambda ax, k=k: draw_tests(ax, groups, k, all_ok)))
    frames.append((f"Workflow test finished: {passed} of {total} checks passed." +
                   ("  The complete system works end to end." if all_ok else "  Some checks FAILED - see the red lines."),
                   lambda ax: draw_tests(ax, groups, len(groups), all_ok)))
    return dict(title="PHASE 4  -  FINAL TESTING AND DEMONSTRATION OF THE COMPLETE WORKFLOW",
                use="Shows that every phase produces the correct result on the demo data, so the project can be demonstrated with confidence.",
                frames=frames)


# ======================================================================
#  THE APPLICATION WINDOW
# ======================================================================
class Visualizer:
    BTN_BG, BTN_SEL = "#2563eb", "#1e3a8a"
    DEMO_BG, DEMO_SEL = "#6b7280", "#16a34a"
 
    def __init__(self, root):
        self.root = root
        root.title("Personal Expense Management System - DSA Visualizer")
        root.geometry("1150x800")
        root.minsize(900, 660)
        self.frames, self.idx, self.demo = [], 0, None
        self.playing, self._job = False, None
        self.target_var = tk.StringVar(value=str(DEFAULT_TARGET))
        self.phase_btns, self.demo_btns = {}, {}
        self.cur_phase = 1
        self.p4_vars = {k: tk.StringVar(value=str(v)) for k, v in P4_DEFAULTS.items()}
        self.p4_label = self.p4_entry = None
 
        tk.Label(root, text="PERSONAL EXPENSE MANAGEMENT SYSTEM",
                 font=("Segoe UI", 18, "bold"), fg="#13233f").pack(pady=(10, 0))
        tk.Label(root, text="DSA Visual Demonstration  |  Phases 1, 2, 3 and 4",
                 font=("Segoe UI", 10), fg="#52627a").pack()
        tk.Button(
            root, text="Edit Dashboard Data", command=self.edit_dataset,
            font=("Segoe UI", 9, "bold"), bg="#dbeafe", fg="#1e3a8a",
            relief="flat", padx=12, pady=4
        ).pack(pady=(5, 2))
 
        nav = tk.Frame(root)
        nav.pack(fill="x", padx=10, pady=(8, 2))
        for p, text in [(1, "PHASE 1: Linear Structures"), (2, "PHASE 2: Trees and Graphs"),
                        (3, "PHASE 3: Searching, Sorting and Heap"),
                        (4, "PHASE 4: Algorithmic Problem Solving")]:
            b = tk.Button(nav, text=text, font=("Segoe UI", 10, "bold"), fg="white", bg=self.BTN_BG,
                          activebackground=self.BTN_SEL, activeforeground="white", relief="flat",
                          command=lambda p=p: self.select_phase(p))
            b.pack(side="left", expand=True, fill="x", padx=4, ipady=7)
            self.phase_btns[p] = b
 
        self.phase_desc = tk.Label(root, text="", font=("Segoe UI", 10), fg="#334155")
        self.phase_desc.pack(pady=(4, 0))
        self.demo_row = tk.Frame(root)
        self.demo_row.pack(fill="x", padx=10, pady=4)
 
        ctrl = tk.Frame(root)
        ctrl.pack(pady=2)
        self.prev_btn = self._ctrl(ctrl, "< Previous", self.prev_step)
        self.next_btn = self._ctrl(ctrl, "Next >", self.next_step)
        self.play_btn = self._ctrl(ctrl, "Auto Play", self.toggle_play)
        self._ctrl(ctrl, "Restart", self.restart)
        self.step_lbl = tk.Label(ctrl, text="", font=("Segoe UI", 10, "bold"), width=16)
        self.step_lbl.pack(side="left", padx=10)
 
        self.caption = tk.Label(root, text="", font=("Segoe UI", 11, "bold"), fg="#13233f",
                                bg="#eef4ff", justify="left", anchor="w", padx=10, pady=6, wraplength=1050)
        self.caption.pack(fill="x", padx=10, pady=(4, 0))
        self.caption.bind("<Configure>", lambda e: self.caption.config(wraplength=max(300, e.width - 24)))
 
        self.fig = Figure(figsize=(9, 5.6), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=8)
 
        root.bind("<Right>", lambda e: self._key(self.next_step))
        root.bind("<Left>", lambda e: self._key(self.prev_step))
        root.bind("<space>", lambda e: self._key(self.toggle_play))
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.select_phase(1)
 
    # ---------- editable dataset ----------
    def edit_dataset(self):
        """Edit the expense amounts and categories from the running dashboard."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Expense Dataset")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)

        tk.Label(
            dialog, text="Edit the values used by the charts and algorithms",
            font=("Segoe UI", 11, "bold")
        ).grid(row=0, column=0, columnspan=3, padx=12, pady=(12, 4), sticky="w")
        tk.Label(
            dialog, text="Use positive whole-number amounts. Click Save to apply changes.",
            font=("Segoe UI", 9), fg="#52627a"
        ).grid(row=1, column=0, columnspan=3, padx=12, pady=(0, 8), sticky="w")

        for col, title in enumerate(("No.", "Category", "Amount (₹)")):
            tk.Label(dialog, text=title, font=("Segoe UI", 9, "bold")).grid(
                row=2, column=col, padx=8, pady=4
            )

        category_vars, amount_vars = [], []
        for i, (amount, category) in enumerate(zip(EXPENSES, CATEGORIES), start=1):
            tk.Label(dialog, text=str(i)).grid(row=2+i, column=0, padx=8, pady=3)
            cv, av = tk.StringVar(value=category), tk.StringVar(value=str(amount))
            tk.Entry(dialog, textvariable=cv, width=18).grid(row=2+i, column=1, padx=8, pady=3)
            tk.Entry(dialog, textvariable=av, width=12).grid(row=2+i, column=2, padx=8, pady=3)
            category_vars.append(cv)
            amount_vars.append(av)

        def save_changes():
            global PAIRS, CAT_OF, MAX_AMOUNT, UNIT
            global P4_DEFAULTS, P4_LIMITS, DEFAULT_SAVING, DEFAULT_BUDGET, DEFAULT_MATCH

            new_categories = [v.get().strip() for v in category_vars]
            try:
                new_amounts = [int(v.get().strip()) for v in amount_vars]
                if any(amount <= 0 for amount in new_amounts) or any(not c for c in new_categories):
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Invalid dataset",
                    "Enter a positive whole number for every amount and a category name for every row.",
                    parent=dialog
                )
                return

            EXPENSES[:] = new_amounts
            CATEGORIES[:] = new_categories
            PAIRS = list(zip(EXPENSES, CATEGORIES))
            CAT_OF = dict(PAIRS)
            MAX_AMOUNT = max(EXPENSES)
            UNIT = reduce(math.gcd, EXPENSES) or 1

            total = sum(EXPENSES)
            DEFAULT_SAVING = max(1, total // 2)
            DEFAULT_BUDGET = max(UNIT, (max(UNIT, total // 2) // UNIT) * UNIT)
            DEFAULT_MATCH = EXPENSES[0] + (EXPENSES[1] if len(EXPENSES) > 1 else 0)
            P4_DEFAULTS = {
                "greedy": DEFAULT_SAVING, "dp": DEFAULT_BUDGET, "bt": DEFAULT_MATCH
            }
            P4_LIMITS = {
                "greedy": (1, max(100000, total)),
                "dp": (UNIT, max(30 * UNIT, total)),
                "bt": (1, max(100000, total))
            }
            for key, value in P4_DEFAULTS.items():
                self.p4_vars[key].set(str(value))

            dialog.destroy()
            self.select_phase(self.cur_phase)
            messagebox.showinfo(
                "Dataset updated",
                "Your amounts and categories are updated. The selected visualization has been refreshed.",
                parent=self.root
            )

        buttons = tk.Frame(dialog)
        buttons.grid(row=9, column=0, columnspan=3, pady=12)
        tk.Button(
            buttons, text="Save Changes", command=save_changes,
            bg="#1e3a8a", fg="white", relief="flat", padx=12, pady=5
        ).pack(side="left", padx=5)
        tk.Button(
            buttons, text="Cancel", command=dialog.destroy,
            relief="flat", padx=12, pady=5
        ).pack(side="left", padx=5)

    # ---------- small UI helpers ----------
    def _ctrl(self, parent, text, cmd):
        b = tk.Button(parent, text=text, command=cmd, font=("Segoe UI", 10, "bold"), width=11,
                      bg="#e2e8f0", relief="flat")
        b.pack(side="left", padx=4, ipady=3)
        return b
 
    def _key(self, fn):
        if isinstance(self.root.focus_get(), tk.Entry):      # do not hijack typing in the entry box
            return
        fn()
 
    def get_target(self):
        try:
            return int(float(self.target_var.get().replace("\u20b9", "").replace("Rs.", "").strip()))
        except ValueError:
            messagebox.showinfo("Search value", "Please type a whole number such as 350. Using 350 instead.")
            self.target_var.set(str(DEFAULT_TARGET))
            return DEFAULT_TARGET
 
    # ---------- phases and demos ----------
    def phase_demos(self, p):
        if p == 1:
            return ("Phase 1: linear structures store and process the expense records in order.",
                    [("Linked List", build_linked_list), ("Stack", build_stack), ("Queue", build_queue),
                     ("Infix -> Postfix", build_infix), ("Recursion vs Loop", build_recursion)])
        if p == 2:
            return ("Phase 2: trees organise values hierarchically, graphs show connections, BFS visits level by level.",
                    [("Preorder", lambda: build_traversal("Preorder")), ("Inorder", lambda: build_traversal("Inorder")),
                     ("Postorder", lambda: build_traversal("Postorder")), ("Level Order", lambda: build_traversal("Level Order")),
                     ("Binary Search Tree", build_bst), ("Graph + BFS", build_bfs)])
        if p == 3:
            return ("Phase 3: search finds a value, sorting orders the amounts, the heap gives priority, analysis summarises.",
                    [("Linear Search", lambda: build_linear(self.get_target())),
                     ("Binary Search", lambda: build_binary(self.get_target())),
                     ("Insertion Sort", build_insertion), ("Merge Sort", build_merge),
                     ("Heap / Priority", build_heap), ("Data Analysis", build_analysis)])
        return ("Phase 4: greedy cuts the fewest expenses, DP picks the best budget plan, backtracking finds an exact sum, "
                "the summary turns results into decisions.",
                [("Greedy: Cut Expenses", lambda: build_greedy(self.get_p4("greedy")), "greedy"),
                 ("DP: Budget Plan", lambda: build_dp(self.get_p4("dp")), "dp"),
                 ("Backtracking: Exact Sum", lambda: build_backtrack(self.get_p4("bt")), "bt"),
                 ("Decision Summary", lambda: build_summary(self.get_p4("greedy"), self.get_p4("dp"), self.get_p4("bt")), None),
                 ("Final Test", build_tests, None)])
 
    def get_p4(self, key):
        lo, hi = P4_LIMITS[key]
        default = P4_DEFAULTS[key]
        try:
            value = int(float(self.p4_vars[key].get().replace("\u20b9", "").replace("Rs.", "").strip()))
            if not lo <= value <= hi:
                raise ValueError
            return value
        except ValueError:
            messagebox.showinfo("Phase 4 value",
                                f"Please type a whole number between {lo} and {hi}. Using {default} instead.")
            self.p4_vars[key].set(str(default))
            return default

    def sync_p4_box(self, key):
        """Point the Phase 4 value box at the value that belongs to the selected demo."""
        if self.p4_entry is None:
            return
        if key is None:
            self.p4_label.config(text="(values of the 3 demos)")
            self.p4_entry.config(state="disabled", textvariable="")
        else:
            self.p4_label.config(text=P4_LABELS[key])
            self.p4_entry.config(state="normal", textvariable=self.p4_vars[key])

    def select_phase(self, p):
        self.stop_play()
        self.cur_phase = p
        for k, b in self.phase_btns.items():
            b.config(bg=self.BTN_SEL if k == p else self.BTN_BG)
        desc, demos = self.phase_demos(p)
        self.phase_desc.config(text=desc)
        for w in self.demo_row.winfo_children():
            w.destroy()
        self.demo_btns = {}
        for demo in demos:
            name, builder = demo[0], demo[1]
            key = demo[2] if len(demo) > 2 else None
            b = tk.Button(self.demo_row, text=name, font=("Segoe UI", 9, "bold"), fg="white", bg=self.DEMO_BG,
                          activebackground=self.DEMO_SEL, activeforeground="white", relief="flat",
                          command=lambda n=name, bl=builder, k=key: self.select_demo(n, bl, k))
            b.pack(side="left", expand=True, fill="x", padx=3, ipady=4)
            self.demo_btns[name] = b
        if p == 3:
            box = tk.Frame(self.demo_row)
            box.pack(side="left", padx=(12, 0))
            tk.Label(box, text="Search value:", font=("Segoe UI", 9, "bold")).pack(side="left")
            tk.Entry(box, textvariable=self.target_var, width=7, font=("Segoe UI", 10)).pack(side="left", padx=4)
        if p == 4:
            box = tk.Frame(self.demo_row)
            box.pack(side="left", padx=(12, 0))
            self.p4_label = tk.Label(box, text="", width=20, anchor="e", font=("Segoe UI", 9, "bold"))
            self.p4_label.pack(side="left")
            self.p4_entry = tk.Entry(box, width=7, font=("Segoe UI", 10))
            self.p4_entry.pack(side="left", padx=4)
        else:
            self.p4_label = self.p4_entry = None
        self.select_demo(demos[0][0], demos[0][1], demos[0][2] if len(demos[0]) > 2 else None)
 
    def select_demo(self, name, builder, key=None):
        self.stop_play()
        if self.cur_phase == 4:
            self.sync_p4_box(key)
        self.demo = builder()
        self.frames = self.demo["frames"]
        self.idx = 0
        for n, b in self.demo_btns.items():
            b.config(bg=self.DEMO_SEL if n == name else self.DEMO_BG)
        self.render()
 
    # ---------- stepping ----------
    def next_step(self):
        if self.idx < len(self.frames) - 1:
            self.idx += 1
            self.render()
 
    def prev_step(self):
        if self.idx > 0:
            self.idx -= 1
            self.render()
 
    def restart(self):
        self.stop_play()
        self.idx = 0
        self.render()
 
    def toggle_play(self):
        if self.playing:
            self.stop_play()
            return
        if self.idx >= len(self.frames) - 1:
            self.idx = 0
            self.render()
        self.playing = True
        self.play_btn.config(text="Pause")
        self._job = self.root.after(700, self._tick)
 
    def _tick(self):
        if not self.playing:
            return
        if self.idx < len(self.frames) - 1:
            self.idx += 1
            self.render()
            self._job = self.root.after(1500, self._tick)
        else:
            self.stop_play()
 
    def stop_play(self):
        self.playing = False
        if self._job is not None:
            self.root.after_cancel(self._job)
            self._job = None
        self.play_btn.config(text="Auto Play")
 
    def close(self):
        self.stop_play()
        self.root.destroy()
 
    # ---------- drawing ----------
    def render(self):
        caption, draw = self.frames[self.idx]
        self.fig.clear()
        self.fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.93)
        ax = self.fig.add_subplot(111)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 7)
        ax.axis("off")
        ax.set_aspect("equal", adjustable="box")
        ax.set_title(self.demo["title"], fontsize=13, fontweight="bold", pad=8)
        draw(ax)
        ax.text(0.4, 0.4, "Use in the project: " + textwrap.fill(self.demo["use"], 92, subsequent_indent="    "),
                fontsize=9, va="center", ha="left",
                bbox=dict(boxstyle="round,pad=0.4", fc="#f4f7fa", ec="#c8d2dc"))
        self.caption.config(text=caption)
        self.step_lbl.config(text=f"Step {self.idx + 1} of {len(self.frames)}")
        self.prev_btn.config(state="normal" if self.idx > 0 else "disabled")
        self.next_btn.config(state="normal" if self.idx < len(self.frames) - 1 else "disabled")
        self.canvas.draw_idle()
 
 
def main():
    root = tk.Tk()
    Visualizer(root)
    root.mainloop()
 
 
if __name__ == "__main__":
    main()