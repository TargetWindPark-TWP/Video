import tkinter as tk
from tkinter import filedialog, messagebox
# 改為從 moviepy.editor 引入，以確保 .resize() 等特效方法能正常作用
from moviepy import VideoFileClip, concatenate_videoclips

def merge_videos():
    # 彈出選取檔案視窗 (輸入)
    file_paths = filedialog.askopenfilenames(
        title="請選取要合併的影片檔案",
        filetypes=[("MP4 files", "*.mp4"), ("All files", "*.*")]
    )

    if not file_paths:
        print("未選取輸入檔案，返回主選單。")
        return

    # 彈出存檔視窗 (輸出)
    output_path = filedialog.asksaveasfilename(
        title="請選擇儲存位置與輸出檔名",
        initialfile="merged_video.mp4",
        defaultextension=".mp4",
        filetypes=[("MP4 files", "*.mp4")]
    )

    if not output_path:
        print("未指定儲存路徑，返回主選單。")
        return

    print(f"正在讀取 {len(file_paths)} 個檔案...")
    
    clips = []
    try:
        # 處理影片
        for path in file_paths:
            clips.append(VideoFileClip(path))

        final_clip = concatenate_videoclips(clips, method="compose")

        # 輸出至使用者選擇的路徑
        print(f"正在匯出影片至：{output_path}")
        final_clip.write_videofile(output_path, codec="libx264")
        
        messagebox.showinfo("完成", f"影片合併成功！\n儲存路徑：{output_path}")

    except Exception as e:
        messagebox.showerror("錯誤", f"發生錯誤：{e}")

    finally:
        # 釋放資源
        for clip in clips:
            clip.close()
        if 'final_clip' in locals():
            final_clip.close()

def remove_audio():
    # 彈出選取檔案視窗 (輸入)
    file_path = filedialog.askopenfilename(
        title="請選取要有聲影片檔案",
        filetypes=[("MP4 files", "*.mp4"), ("All files", "*.*")]
    )

    if not file_path:
        print("未選取輸入檔案，返回主選單。")
        return

    # 彈出存檔視窗 (輸出)
    output_path = filedialog.asksaveasfilename(
        title="請選擇儲存位置與輸出檔名",
        initialfile="muted_video.mp4",
        defaultextension=".mp4",
        filetypes=[("MP4 files", "*.mp4")]
    )

    if not output_path:
        print("未指定儲存路徑，返回主選單。")
        return

    print(f"正在讀取檔案：{file_path} ...")
    
    try:
        # 讀取影片並移除聲音
        clip = VideoFileClip(file_path)
        muted_clip = clip.without_audio()

        # 輸出至使用者選擇的路徑
        print(f"正在匯出無聲影片至：{output_path}")
        muted_clip.write_videofile(output_path, codec="libx264")
        
        messagebox.showinfo("完成", f"影片聲音移除成功！\n儲存路徑：{output_path}")

    except Exception as e:
        messagebox.showerror("錯誤", f"發生錯誤：{e}")

    finally:
        # 釋放資源
        if 'clip' in locals():
            clip.close()
        if 'muted_clip' in locals():
            muted_clip.close()

def compress_video(root_window):
    # 彈出選取檔案視窗 (輸入)
    file_path = filedialog.askopenfilename(
        title="請選取要壓縮的影片檔案",
        filetypes=[("MP4 files", "*.mp4"), ("All files", "*.*")]
    )

    if not file_path:
        print("未選取輸入檔案，返回主選單。")
        return

    # 建立一個小視窗來選擇壓縮比例
    ratio_var = tk.DoubleVar()
    ratio_var.set(0.0)

    top = tk.Toplevel(root_window)
    top.title("選擇壓縮比例")
    
    # 【修改重點 1】手動計算並讓視窗置中，避免 Tcl 語法在子視窗造成中斷
    window_width = 250
    window_height = 180
    screen_width = top.winfo_screenwidth()
    screen_height = top.winfo_screenheight()
    center_x = int(screen_width / 2 - window_width / 2)
    center_y = int(screen_height / 2 - window_height / 2)
    top.geometry(f"{window_width}x{window_height}+{center_x}+{center_y}")
    
    # 【修改重點 2】移除 top.transient(root_window)，因為主視窗已被隱藏，此設定在 Windows 上容易導致畫面空白
    top.grab_set()

    # 建立 UI 元件
    tk.Label(top, text="請選擇要縮小至原本的：", font=("微軟正黑體", 10)).pack(pady=10)

    def set_ratio(val):
        ratio_var.set(val)
        top.destroy()

    tk.Button(top, text="70%", command=lambda: set_ratio(0.70), width=15).pack(pady=3)
    tk.Button(top, text="50%", command=lambda: set_ratio(0.50), width=15).pack(pady=3)
    tk.Button(top, text="25%", command=lambda: set_ratio(0.25), width=15).pack(pady=3)

    # 【修改重點 3】強制更新畫面，確保按鈕成功渲染後再進入等待
    top.update()

    # 等待使用者選擇完畢 (視窗關閉)
    root_window.wait_window(top)

    ratio = ratio_var.get()
    if ratio == 0.0:
        print("未選擇壓縮比例，返回主選單。")
        return

    # 彈出存檔視窗 (輸出)
    output_path = filedialog.asksaveasfilename(
        title="請選擇儲存位置與輸出檔名",
        initialfile=f"compressed_{int(ratio*100)}%_video.mp4",
        defaultextension=".mp4",
        filetypes=[("MP4 files", "*.mp4")]
    )

    if not output_path:
        print("未指定儲存路徑，返回主選單。")
        return

    print(f"正在讀取檔案並準備縮放至 {int(ratio*100)}%：{file_path} ...")
    
    try:
        # 讀取影片並縮放解析度
        clip = VideoFileClip(file_path)
        
        # 注意：如果是最新版 MoviePy v2.0+，請使用 resized；舊版請使用 resize
        resized_clip = clip.resized(ratio) 

        # 輸出至使用者選擇的路徑
        print(f"正在匯出壓縮影片至：{output_path}")
        resized_clip.write_videofile(output_path, codec="libx264")
        
        messagebox.showinfo("完成", f"影片壓縮 ({int(ratio*100)}%) 成功！\n儲存路徑：{output_path}")

    except Exception as e:
        messagebox.showerror("錯誤", f"發生錯誤：{e}")

    finally:
        # 釋放資源
        if 'clip' in locals():
            clip.close()
        if 'resized_clip' in locals():
            resized_clip.close()

def main():
    # 初始化主要的 tkinter 視窗作為選單
    root = tk.Tk()
    root.title("影片處理工具")
    root.geometry("300x200")
    # 將視窗置中
    root.eval('tk::PlaceWindow . center')

    # 封裝執行函式，執行時隱藏主選單，完成後恢復顯示
    def run_merge():
        root.withdraw()
        merge_videos()
        root.deiconify()

    def run_remove_audio():
        root.withdraw()
        remove_audio()
        root.deiconify()

    def run_compress():
        root.withdraw()
        # 將 root 傳遞進去以便建立 Toplevel 子視窗
        compress_video(root)
        root.deiconify()

    # 建立 UI 元件
    tk.Label(root, text="請選擇要使用的功能：", font=("微軟正黑體", 11)).pack(pady=10)
    tk.Button(root, text="1. 合併多部影片", width=20, command=run_merge).pack(pady=5)
    tk.Button(root, text="2. 移除影片聲音", width=20, command=run_remove_audio).pack(pady=5)
    tk.Button(root, text="3. 壓縮影片大小", width=20, command=run_compress).pack(pady=5)

    root.mainloop()

if __name__ == "__main__":
    main()