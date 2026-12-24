import zipfile, shutil, subprocess, os

os.makedirs("ar_out", exist_ok=True)
with zipfile.ZipFile("base_clean.apk", "r") as zin, zipfile.ZipFile("ar_out/base_raw.apk", "w") as zout:
    for item in zin.infolist():
        if item.filename == "assets/index.android.bundle":
            zout.writestr("assets/index.android.bundle", open("bundle_ar.bin", "rb").read(), compress_type=zipfile.ZIP_STORED)
        else:
            zout.writestr(item, zin.read(item.filename))
subprocess.run(["zipalign", "-p", "-f", "4", "ar_out/base_raw.apk", "ar_out/base.apk"], check=True)
shutil.copy("test_signed/split_config.arm64_v8a.apk", "ar_out/split_config.arm64_v8a.apk")
shutil.copy("test_signed/split_config.xxxhdpi.apk", "ar_out/split_config.xxxhdpi.apk")

if not os.path.exists("my_ar.keystore"):
    subprocess.run(["keytool", "-genkeypair", "-v", "-keystore", "my_ar.keystore", "-alias", "ar", "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000", "-storepass", "123456", "-keypass", "123456", "-dname", "CN=SolarmanAR"], check=True)
for apk in ["base.apk", "split_config.arm64_v8a.apk", "split_config.xxxhdpi.apk"]:
    subprocess.run(["apksigner", "sign", "--ks", "my_ar.keystore", "--ks-pass", "pass:123456", f"ar_out/{apk}"], check=True)

with zipfile.ZipFile("/sdcard/Download/Solarman_Arabic.apks", "w") as z:
    for apk in ["base.apk", "split_config.arm64_v8a.apk", "split_config.xxxhdpi.apk"]:
        z.write(f"ar_out/{apk}", apk)
print("DONE! Saved to /sdcard/Download/Solarman_Arabic.apks")
