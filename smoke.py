"""Exercise every stage, skipping only the display delays."""
from walk_first_live import QApplication,First
app=QApplication([])
demo=First()
demo.delay=lambda _:None
for i in range(11):
    demo.action()
    assert demo.n==i+1
    print(i,demo.status.text(),flush=True)
assert demo.path.is_file()
demo.reset()
assert demo.n==0
