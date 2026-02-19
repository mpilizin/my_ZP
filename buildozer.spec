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

# (str) Application icon for iOS
#ios.icon.filename = %(source.dir)s/icon.png

# (str) Application icon for macOS
#osx.icon.filename = %(source.dir)s/icon.png

# (str) Presplash background image
#presplash.filename = %(source.dir)s/presplash.png

# (str) Application versioning
version = 1.0.0

# (str) Application versioning (method 2)
# version.regex = __version__ = ['"](.*)['"]
# version.filename = %(source.dir)s/main.py

# (list) Requirements (using pip terminology)
#android.gradle_dependencies = 'com.android.support:support-annotations:28.0.0'

# (bool) Enable AndroidX
android.enable_androidx = True

# (list) Android permissions
android.permissions = INTERNET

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

# (str) Android NDK directory (if empty, it will be automatically downloaded)
#android.ndk_path =

# (str) Android SDK directory (if empty, it will be automatically downloaded)
#android.sdk_path =

# (str) Android ANT directory (if empty, it will be automatically downloaded)
#android.ant_path =

# (bool) If True, then we don't build the native components.
#android.no_native = False

# (bool) If True, then use the llvm compiler for android
android.ndk_compiler = clang

# (str) Path to the Android app theme
#android.theme = @android:style/Theme.NoTitleBar

# (list) Pattern to whitelist for the whole project
android.whitelist_src =

# (str) Path to a custom AndroidManifest.xml template
#android.manifest = %(source.dir)s/AndroidManifest.xml

# (list) Android extra resource directories
#android.extra_res_dirs =

# (str) Path to a custom Android strings.xml template
#android.strings = %(source.dir)s/strings.xml

# (str) A filename or pattern to use when signing the APKs
#android.keystore =

# (str) The full name of your key
#android.keyalias =

# (str) The password for your key
#android.keyalias.password =

# (list) A list of system libraries to add
#android.add_src =

# (list) Java files to add
#android.add_src =

# (list) Gradle dependencies to add
#android.gradle_dependencies =

# (bool) Disable the automatic inclusion of gms and play services
#android.no_play_services = False

# (str) The Android arch to build for
android.arch = arm64-v8a

# (int) Maximum number of concurrent Java processes
#android.concurrent_java_processes = 4

# (str) The Android logcat filters to use
#android.logcat_filters =

# (bool) If set, will parse the Python source and distribute only the import
#android.add_src =

# (bool) Copy the Python source instead of symlinking
#android.copy_python_src = False

# (str) The python style to use (python2, python3, python3crystax)
android.python_version = 3

# (bool) Enable the android storage permission
android.storage_permission = True

# (list) Android addtional libraries to copy into libs
#android.add_libs_arm =

# (bool) Enable the splash screen
android.enable_splash_screen = False

# (str) The screen orientation (landscape, portrait, sensor, user)
android.orientation = portrait

# (bool) If True, the app will be able to run multiple instances
android.allow_multiple_instances = False

# (bool) If True, the app will be debuggable
android.debug = False

# (bool) If True, the app will be compiled with the android:debuggable="true" flag
android.debuggable = False

# (bool) If True, the app will be compiled with the android:extractNativeLibs="true" flag
android.extract_native_libs = True

# (str) The Android theme to use
android.theme = @android:style/Theme.DeviceDefault.NoActionBar

# (list) A list of Java files to add to the build
#android.add_java_src =

# (list) A list of Java files to add to the build
#android.add_java_src =

# (bool) If True, the app will use the legacy storage system
android.use_legacy_storage = False

# (str) The path to the private key to sign the APK
#android.private_key =

# (str) The path to the public key to sign the APK
#android.public_key =

# (str) The password for the private key
#android.private_key_password =

# (str) The password for the public key
#android.public_key_password =

# (bool) If True, the app will be compiled with the android:largeHeap="true" flag
android.large_heap = False

# (str) The window size for the app
#window.size = 400x700

# (bool) If True, the app will be compiled with the android:resizeableActivity="true" flag
android.resizeable_activity = False

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug, 3 = trace)
log_level = 2

# (bool) Display the build process
warn_on_root = True

# (str) Path to the build directory
build_dir = ./.buildozer

# (str) Path to the bin directory
bin_dir = ./bin

# (str) The Android SDK directory
#android.sdk_path =

# (str) The Android NDK directory
#android.ndk_path =

# (str) The Android ANT directory
#android.ant_path =

# (str) The Android SDK version to use
#android.sdk_version =

# (str) The Android NDK version to use
#android.ndk_version =

# (bool) If True, the app will be compiled with the android:debuggable="true" flag
#android.debuggable = False

# (list) A list of recipes to ignore
#android.ignore_recipes =

# (list) A list of recipes to include
#android.include_recipes =

# (list) A list of Java files to add to the build
#android.add_java_src =

# (list) A list of Java files to add to the build
#android.add_java_src =

# (bool) If True, the app will be compiled with the android:largeHeap="true" flag
#android.large_heap = False

# (str) The window size for the app
#window.size = 400x700

# (bool) If True, the app will be compiled with the android:resizeableActivity="true" flag
#android.resizeable_activity = False

[app]

# (str) Title of your application
title = Money Tracker

# (str) Package name
package.name = moneytracker

# (str) Package domain (needed for android/ios packaging)
package.domain = org.moneytracker.app
