IMPORTANT:
The initial API endpoint streams a downloaded file. The cleanup should happen
after the response has finished streaming. See the main.py implementation:
FileResponse should use a BackgroundTask(shutil.rmtree, temp_dir, ignore_errors=True).
