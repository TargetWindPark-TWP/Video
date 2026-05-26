import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from moviepy import VideoFileClip
from proglog import ProgressBarLogger

class TkProgressLogger(ProgressBarLogger):
    """
    自訂的進度追蹤器，用來攔截 MoviePy 的進度並回傳給對應的 Tkinter 進度條
    """
    def __init__(self, update_callback):
        super().__init__()
        self.update_callback = update_callback

    def bars_callback(self, bar, attr, value, old_value=None):
        if bar == 't':
            total = self.bars[bar].get('total', 1)
            percentage = (value / total) * 100 if total > 0 else 0
            self.update_callback(percentage)

class VideoProcessorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("影片批次剪輯與轉檔工具")
        self.root.geometry("950x700") # 稍微加寬以容納檔名輸入框
        
        self.video_entries = []
        self.output_dir_var = tk.StringVar(value=os.getcwd()) # 預設儲存路徑為目前資料夾
        
        self.create_widgets()

    def create_widgets(self):
        # ==========================================
        # 上方控制區 (匯入、選路徑、開始處理)
        # ==========================================
        top_frame = tk.Frame(self.root, pady=10)
        top_frame.pack(side=tk.TOP, fill=tk.X, padx=10)
        
        # 匯入影片按鈕
        btn_add_video = tk.Button(top_frame, text="＋ 批次匯入影片", command=self.import_videos, font=("Arial", 11), bg="#4CAF50", fg="white")
        btn_add_video.pack(side=tk.LEFT)
        
        # 選擇儲存路徑按鈕與標籤
        btn_select_dir = tk.Button(top_frame, text="📁 選擇儲存資料夾", command=self.select_output_dir, font=("Arial", 11))
        btn_select_dir.pack(side=tk.LEFT, padx=(20, 5))
        
        lbl_dir = tk.Label(top_frame, textvariable=self.output_dir_var, fg="#555555")
        lbl_dir.pack(side=tk.LEFT)
        
        # 開始處理按鈕
        self.btn_process = tk.Button(top_frame, text="▶ 開始處理", command=self.start_processing, font=("Arial", 11, "bold"), bg="#008CBA", fg="white")
        self.btn_process.pack(side=tk.RIGHT)

        # ==========================================
        # 任務清單區 (可捲動)
        # ==========================================
        self.canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        
        self.scrollable_frame = ttk.Frame(self.canvas)
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # ==========================================
        # 底部狀態列
        # ==========================================
        bottom_frame = tk.Frame(self.root, padx=10, pady=5)
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.status_var = tk.StringVar()
        self.status_var.set("就緒。請先匯入影片。")
        status_label = tk.Label(bottom_frame, textvariable=self.status_var, anchor=tk.W, font=("Arial", 10))
        status_label.pack(side=tk.LEFT, fill=tk.X)

    def select_output_dir(self):
        """選擇輸出檔案要存放的資料夾"""
        directory = filedialog.askdirectory(title="選擇儲存資料夾")
        if directory:
            self.output_dir_var.set(directory)

    def import_videos(self):
        file_paths = filedialog.askopenfilenames(
            title="選擇要匯入的影片",
            filetypes=[("Video Files", "*.mp4 *.avi *.mov *.mkv")]
        )
        for path in file_paths:
            self.add_video_panel(path)

    def add_video_panel(self, file_path):
        """在介面上新增一個影片區塊"""
        vid_frame = tk.LabelFrame(self.scrollable_frame, text=os.path.basename(file_path), font=("Arial", 10, "bold"), padx=10, pady=5)
        vid_frame.pack(fill=tk.X, padx=5, pady=5, expand=True)
        
        # 建立儲存剪輯區段 UI 的容器
        clips_container = tk.Frame(vid_frame)
        clips_container.pack(fill=tk.X, pady=5)
        
        # 專屬此影片的進度條
        prog_var = tk.DoubleVar()
        prog_bar = ttk.Progressbar(vid_frame, variable=prog_var, maximum=100, mode='determinate')
        prog_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(5, 0))
        
        video_data = {
            "file_path": file_path,
            "clips_container": clips_container,
            "clip_entries": [],
            "progress_var": prog_var # 儲存進度條變數參考
        }
        self.video_entries.append(video_data)
        
        # 新增預設區段與按鈕
        self.add_clip_row(video_data)
        btn_add_clip = tk.Button(vid_frame, text="＋ 新增剪輯時間區段", command=lambda: self.add_clip_row(video_data))
        btn_add_clip.pack(anchor=tk.W, pady=2)

    def add_clip_row(self, video_data):
        """在特定影片下新增一行時間與檔名設定"""
        row_frame = tk.Frame(video_data["clips_container"])
        row_frame.pack(fill=tk.X, pady=2)
        
        tk.Label(row_frame, text="開始時間(秒):").pack(side=tk.LEFT)
        start_entry = tk.Entry(row_frame, width=6)
        start_entry.insert(0, "0")
        start_entry.pack(side=tk.LEFT, padx=3)
        
        tk.Label(row_frame, text="結束時間(秒):").pack(side=tk.LEFT)
        end_entry = tk.Entry(row_frame, width=6)
        end_entry.pack(side=tk.LEFT, padx=3)
        
        keep_audio_var = tk.BooleanVar(value=True)
        chk_audio = tk.Checkbutton(row_frame, text="保留音軌", variable=keep_audio_var)
        chk_audio.pack(side=tk.LEFT, padx=5)
        
        tk.Label(row_frame, text="自訂檔名:").pack(side=tk.LEFT, padx=(10, 0))
        filename_entry = tk.Entry(row_frame, width=20)
        filename_entry.pack(side=tk.LEFT, padx=3)
        
        video_data["clip_entries"].append({
            "start": start_entry,
            "end": end_entry,
            "keep_audio": keep_audio_var,
            "filename": filename_entry
        })

    def start_processing(self):
        batch_jobs = self.collect_jobs_data()
        
        if not batch_jobs:
            messagebox.showwarning("警告", "沒有有效的剪輯任務可執行！請確認時間欄位是否有輸入。")
            return
            
        self.btn_process.config(state=tk.DISABLED)
        
        thread = threading.Thread(target=self.process_videos_thread, args=(batch_jobs,))
        thread.daemon = True
        thread.start()

    def collect_jobs_data(self):
        jobs = []
        output_dir = self.output_dir_var.get()
        
        # 若資料夾不存在則建立
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir)
            except Exception as e:
                messagebox.showerror("路徑錯誤", f"無法建立儲存資料夾：\n{e}")
                return []

        for vid_data in self.video_entries:
            file_path = vid_data["file_path"]
            clips = []
            
            for idx, clip_ui in enumerate(vid_data["clip_entries"]):
                start_val = clip_ui["start"].get()
                end_val = clip_ui["end"].get()
                keep_audio = clip_ui["keep_audio"].get()
                custom_filename = clip_ui["filename"].get().strip()
                
                try:
                    if not start_val or not end_val:
                        continue 
                    
                    start_time = float(start_val)
                    end_time = float(end_val)
                    
                    # 決定檔名 (如果有自訂檔名就用自訂的，否則自動產生)
                    if custom_filename:
                        if not custom_filename.lower().endswith('.mp4'):
                            custom_filename += '.mp4'
                        final_filename = custom_filename
                    else:
                        base_name, _ = os.path.splitext(os.path.basename(file_path))
                        audio_status = "audio" if keep_audio else "muted"
                        final_filename = f"{base_name}_clip{idx+1}_{audio_status}.mp4"
                    
                    # 將儲存路徑與檔名結合
                    output_path = os.path.join(output_dir, final_filename)
                    
                    clips.append({
                        "start_time": start_time,
                        "end_time": end_time,
                        "keep_audio": keep_audio,
                        "output_path": output_path
                    })
                except ValueError:
                    pass
                    
            if clips:
                jobs.append({
                    "input_file": file_path, 
                    "clips": clips,
                    "progress_var": vid_data["progress_var"] # 將對應的進度條變數傳入任務中
                })
        return jobs

    def process_videos_thread(self, batch_jobs):
        try:
            for job in batch_jobs:
                input_file = job['input_file']
                clips_config = job['clips']
                progress_var = job['progress_var']
                
                # 替每一個影片建立專屬的 Logger，綁定該影片的進度條變數
                logger = TkProgressLogger(lambda p, var=progress_var: self.root.after(0, var.set, p))
                
                self.root.after(0, self.status_var.set, f"正在載入: {os.path.basename(input_file)}")
                video = VideoFileClip(input_file)
                
                for clip_info in clips_config:
                    output_path = clip_info['output_path']
                    self.root.after(0, self.status_var.set, f"正在匯出: {os.path.basename(output_path)}")
                    
                    # 每個新區段開始前，將該影片的進度條歸零
                    self.root.after(0, progress_var.set, 0) 
                    
                    subclip = video.subclipped(clip_info['start_time'], clip_info['end_time'])
                    
                    if not clip_info['keep_audio']:
                        subclip = subclip.with_audio(None)
                        
                    subclip.write_videofile(
                        output_path, 
                        codec="libx264", 
                        audio_codec="aac" if clip_info['keep_audio'] else None,
                        logger=logger
                    )
                
                video.close()
                # 單個影片的所有區段處理完畢後，將該影片的進度條設為 100%
                self.root.after(0, progress_var.set, 100) 
                
            self.root.after(0, self.processing_complete)
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("錯誤", f"處理過程中發生錯誤：\n{str(e)}"))
            self.root.after(0, self.reset_ui_state)

    def processing_complete(self):
        self.status_var.set("✅ 所有影片處理完成！")
        messagebox.showinfo("完成", f"批次剪輯與轉檔已全數處理完畢！\n檔案已儲存至：{self.output_dir_var.get()}")
        self.reset_ui_state()

    def reset_ui_state(self):
        self.btn_process.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = VideoProcessorApp(root)
    root.mainloop()