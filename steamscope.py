import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import pg8000.dbapi

root = tk.Tk()
root.title('SteamScope | Steam Game Analytics')
root.geometry('1100x650')
password = simpledialog.askstring('Database login', 'PostgreSQL password:', show='*', parent=root)
if password is None:
    root.destroy()
    raise SystemExit
try:
    conn = pg8000.dbapi.connect(host='localhost', port=5432, database='steamscope', user='postgres', password=password)
except Exception as e:
    messagebox.showerror('Connection failed', str(e))
    root.destroy()
    raise SystemExit

def query(sql, params=()):
    cur = conn.cursor()
    try:
        cur.execute(sql, params)
        rows = cur.fetchall() if cur.description else []
        conn.commit()
        return rows
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()

style = ttk.Style(root)
style.theme_use('clam')
style.configure('Treeview', rowheight=28)
style.configure('TButton', padding=7)
header = tk.Frame(root, bg='#172b40', padx=20, pady=16)
header.pack(fill='x')
tk.Label(header, text='SteamScope', font=('Segoe UI', 24, 'bold'), bg='#172b40', fg='white').pack(anchor='w')
tk.Label(header, text='Steam game catalog and analytics', bg='#172b40', fg='#c5d9eb').pack(anchor='w')
bar = ttk.Frame(root, padding=12)
bar.pack(fill='x')
term = tk.StringVar()
field = tk.StringVar(value='Name')
ttk.Label(bar, text='Search by:').pack(side='left')
ttk.Combobox(bar, textvariable=field, values=['Name','Developer','Publisher','Genre'], state='readonly', width=13).pack(side='left', padx=8)
entry = ttk.Entry(bar, textvariable=term, width=40)
entry.pack(side='left', padx=5)
cols = ('ID','Name','Release date','Review score','Developer','Publisher')
frame = ttk.Frame(root, padding=(12,0,12,0))
frame.pack(fill='both', expand=True)
tree = ttk.Treeview(frame, columns=cols, show='headings')
for c,w in zip(cols,[85,290,110,100,210,210]):
    tree.heading(c,text=c)
    tree.column(c,width=w)
scroll = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
tree.configure(yscrollcommand=scroll.set)
scroll.pack(side='right',fill='y')
tree.pack(fill='both',expand=True)
status = tk.StringVar(value='Connected to PostgreSQL')
ttk.Label(root,textvariable=status,padding=12).pack(anchor='w')
def search(event=None):
    column = {'Name':'g.name','Developer':'s.developer','Publisher':'s.publisher','Genre':'s.genres'}[field.get()]
    try:
        rows = query(f'''SELECT g.app_id,g.name,g.release_date,r.review_score,s.developer,s.publisher FROM public.games g LEFT JOIN public.reviews r ON g.app_id=r.app_id LEFT JOIN public.steamspy s ON g.app_id=s.app_id WHERE {column} ILIKE %s ORDER BY g.name,g.app_id LIMIT 500''', ('%'+term.get()+'%',))
        tree.delete(*tree.get_children())
        for row in rows:
            tree.insert('', 'end', values=[v if v is not None else 'N/A' for v in row])
        status.set(f'{len(rows)} results displayed (maximum 500) | Connected to PostgreSQL')
    except Exception as e:
        messagebox.showerror('Search error',str(e))
def details(event=None):
    selected = tree.selection()
    if not selected:
        messagebox.showinfo('Game details','Select a game first.')
        return
    app_id = int(tree.item(selected[0],'values')[0])
    try:
        rows = query('''SELECT g.name,g.release_date,g.type,g.is_free,r.review_score,r.positive,r.negative,s.developer,s.publisher,s.genres,s.owners_range,s.concurrent_users_yesterday,s.playtime_average_forever FROM public.games g LEFT JOIN public.reviews r ON g.app_id=r.app_id LEFT JOIN public.steamspy s ON g.app_id=s.app_id WHERE g.app_id=%s''',(app_id,))
        labels = ['Name','Release date','Type','Free (1=yes)','Review score','Positive reviews','Negative reviews','Developer','Publisher','Genres','Estimated owners','Concurrent users (dataset)','Average playtime (minutes)']
        if rows:
            messagebox.showinfo('Game details','\n'.join(f'{k}: {v if v is not None else "N/A"}' for k,v in zip(labels,rows[0])))
    except Exception as e:
        messagebox.showerror('Details error',str(e))
ttk.Button(bar,text='Search',command=search).pack(side='left',padx=5)
ttk.Button(bar,text='Game details',command=details).pack(side='left',padx=5)
entry.bind('<Return>',search)
tree.bind('<Double-1>',details)
def close():
    conn.close()
    root.destroy()
root.protocol('WM_DELETE_WINDOW',close)
search()
root.mainloop()
