[app]

# (str) Title of your application
title = Money Tracker

# (str) Package name
package.name = moneytracker

# (str) Package domain (needed for android/ios packaging)
package.domain = org.moneytracker.app

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include
source.include_exts = py,png,jpg,kv,atlas,txt

# (list) List of inclusions
source.include_patterns = icon.png

# (list) Requirements
requirements = python3,kivy==2.1.0

# (str) Application icon for Android
icon.filename = icon.png

# (str) Application versioning
version = 1.0.0

# (int) Android API version to use
android.api = 33

# (int) Minimum API version
android.minapi = 21

# (int) Android SDK version to use
android.sdk = 33

# (str) Android NDK version to use
android.ndk = 25b

# (bool) Android NDK r17 compatibility
android.ndk_compatibility = True

# (bool) Use Android's private libraries
android.use_private_libraries = True

# (str) The Android arch to build for
android.arch = arm64-v8a

# (str) The Python version to use
android.python_version = 3

# (bool) Enable the android storage permission
android.storage_permission = True

# (str) The screen orientation (landscape, portrait, sensor, user)
android.orientation = portrait

# (bool) If True, the app will be debuggable
android.debug = False

# (bool) If True, the app will be compiled with the android:debuggable="true" flag
android.debuggable = False

# (str) The Android theme to use
android.theme = @android:style/Theme.DeviceDefault.NoActionBar

# (bool) If True, the app will use the legacy storage system
android.use_legacy_storage = False

# (bool) If True, the app will be compiled with the android:largeHeap="true" flag
android.large_heap = False

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug, 3 = trace)
log_level = 2

# (bool) Display the build process
warn_on_root = True

# (str) Path to the build directory
build_dir = ./.buildozer

# (str) Path to the bin directory
bin_dir = ./bin
