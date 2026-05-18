#!/usr/bin/env python3
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

from ncm_converter import parse_ncm_file, decrypt_audio, choose_output_path, metadata_pretty


class NcmConverterGui(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('NCM 转换器')
        self.geometry('520x260')
        self.resizable(False, False)

        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.status_text = tk.StringVar(value='请选择一个 .ncm 文件。')

        self.create_widgets()

    def create_widgets(self):
        frame = tk.Frame(self, padx=12, pady=12)
        frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(frame, text='输入 NCM 文件:').grid(row=0, column=0, sticky='w')
        tk.Entry(frame, textvariable=self.input_path, width=52).grid(row=1, column=0, columnspan=3, sticky='w')
        tk.Button(frame, text='浏览...', width=10, command=self.choose_input).grid(row=1, column=3, padx=6)

        tk.Label(frame, text='输出文件路径（可选）:').grid(row=2, column=0, sticky='w', pady=(12, 0))
        tk.Entry(frame, textvariable=self.output_path, width=52).grid(row=3, column=0, columnspan=3, sticky='w')
        tk.Button(frame, text='浏览...', width=10, command=self.choose_output).grid(row=3, column=3, padx=6)

        tk.Button(frame, text='开始转换', width=16, command=self.start_conversion).grid(row=4, column=0, columnspan=2, pady=18)
        tk.Button(frame, text='退出', width=12, command=self.quit).grid(row=4, column=2, columnspan=2)

        status_frame = tk.LabelFrame(frame, text='状态', padx=8, pady=8)
        status_frame.grid(row=5, column=0, columnspan=4, sticky='we')
        tk.Label(status_frame, textvariable=self.status_text, justify='left', wraplength=480).pack(fill=tk.BOTH)

    def choose_input(self):
        path = filedialog.askopenfilename(
            title='选择 NCM 文件',
            filetypes=[('NCM files', '*.ncm'), ('All files', '*.*')],
        )
        if path:
            self.input_path.set(path)
            self.status_text.set('已选择输入文件。请检查输出路径后开始转换。')
            self.set_default_output(path)

    def choose_output(self):
        if not self.input_path.get():
            messagebox.showinfo('提示', '请先选择输入文件。')
            return
        default_path = self.output_path.get() or self.suggest_output_path()
        path = filedialog.asksaveasfilename(
            title='保存输出文件',
            defaultextension=os.path.splitext(default_path)[1],
            initialfile=os.path.basename(default_path),
            initialdir=os.path.dirname(default_path) or os.getcwd(),
            filetypes=[('Audio files', '*.mp3 *.flac *.wav *.m4a *.ape'), ('All files', '*.*')],
        )
        if path:
            self.output_path.set(path)

    def set_default_output(self, input_path):
        try:
            _, meta, offset = parse_ncm_file(input_path)
            suggested = choose_output_path(input_path, meta)
        except Exception:
            suggested = os.path.splitext(input_path)[0] + '.mp3'
        self.output_path.set(suggested)

    def suggest_output_path(self):
        if self.output_path.get():
            return self.output_path.get()
        if self.input_path.get():
            try:
                _, meta, offset = parse_ncm_file(self.input_path.get())
                return choose_output_path(self.input_path.get(), meta)
            except Exception:
                return os.path.splitext(self.input_path.get())[0] + '.mp3'
        return ''

    def start_conversion(self):
        input_path = self.input_path.get().strip()
        if not input_path:
            messagebox.showwarning('警告', '请输入要转换的 NCM 文件路径。')
            return
        if not os.path.isfile(input_path):
            messagebox.showerror('错误', f'未找到输入文件: {input_path}')
            return

        output_path = self.output_path.get().strip() or self.suggest_output_path()
        if not output_path:
            messagebox.showwarning('警告', '请指定输出文件路径。')
            return

        self.disable_controls(True)
        self.status_text.set('正在转换，请稍候...')
        thread = threading.Thread(target=self.convert_file, args=(input_path, output_path), daemon=True)
        thread.start()

    def _set_children_state(self, widget, state):
        for child in widget.winfo_children():
            if isinstance(child, (tk.Button, tk.Entry)):
                child.configure(state=state)
            self._set_children_state(child, state)

    def disable_controls(self, disabled: bool):
        state = 'disabled' if disabled else 'normal'
        self._set_children_state(self, state)

    def convert_file(self, input_path, output_path):
        try:
            key, meta, offset = parse_ncm_file(input_path)
            decrypt_audio(input_path, output_path, key, offset)
            info = metadata_pretty(meta)
            self.status_text.set(f'转换完成:\n输出: {output_path}\n{info}')
            messagebox.showinfo('完成', f'转换成功！\n输出文件: {output_path}')
        except Exception as exc:
            self.status_text.set(f'转换失败: {exc}')
            messagebox.showerror('错误', f'转换失败: {exc}')
        finally:
            self.disable_controls(False)


def main():
    app = NcmConverterGui()
    app.mainloop()


if __name__ == '__main__':
    main()
