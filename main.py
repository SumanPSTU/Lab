import sys
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QToolBar,
    QStatusBar, QProgressBar, QSplitter
)
from PyQt6.QtGui import QAction, QKeySequence, QShortcut
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineSettings, QWebEngineProfile, QWebEnginePage

class BisectionView(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Title
        title = QLabel("Bisection Method Calculator")
        title.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)

        # Function input
        func_label = QLabel("Function f(x):")
        self.func_input = QLineEdit("x**3 - x - 2")  # Example function
        layout.addWidget(func_label)
        layout.addWidget(self.func_input)

        # Interval inputs
        interval_layout = QHBoxLayout()

        a_layout = QVBoxLayout()
        a_label = QLabel("a (lower bound):")
        self.a_input = QLineEdit("1")
        a_layout.addWidget(a_label)
        a_layout.addWidget(self.a_input)

        b_layout = QVBoxLayout()
        b_label = QLabel("b (upper bound):")
        self.b_input = QLineEdit("2")
        b_layout.addWidget(b_label)
        b_layout.addWidget(self.b_input)

        interval_layout.addLayout(a_layout)
        interval_layout.addLayout(b_layout)
        layout.addLayout(interval_layout)

        # Tolerance input
        tol_label = QLabel("Tolerance:")
        self.tol_input = QLineEdit("0.0001")
        layout.addWidget(tol_label)
        layout.addWidget(self.tol_input)

        # Calculate button
        self.calc_btn = QPushButton("Calculate Root")
        self.calc_btn.clicked.connect(self.calculate_bisection)
        layout.addWidget(self.calc_btn)

        # Results area
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        layout.addWidget(self.result_text)

        layout.addStretch()

    def calculate_bisection(self):
        try:
            # Parse inputs
            func_str = self.func_input.text()
            a = float(self.a_input.text())
            b = float(self.b_input.text())
            tol = float(self.tol_input.text())

            # Define the function
            def f(x):
                return eval(func_str)

            # Check if initial values are valid
            if f(a) * f(b) >= 0:
                self.result_text.setText("Error: f(a) and f(b) must have opposite signs!")
                return

            # Bisection method
            iterations = []
            while (b - a) / 2 > tol:
                c = (a + b) / 2
                iterations.append(f"x = {c:.6f}, f(x) = {f(c):.6f}")

                if f(c) == 0:
                    break
                elif f(a) * f(c) < 0:
                    b = c
                else:
                    a = c

            root = (a + b) / 2

            # Display results
            self.result_text.clear()
            self.result_text.append("=== BISECTION METHOD RESULTS ===\n")
            self.result_text.append(f"Function: f(x) = {func_str}")
            self.result_text.append(f"Root found: x ≈ {root:.10f}")
            self.result_text.append(f"f(root) ≈ {f(root):.10e}")
            self.result_text.append(f"Number of iterations: {len(iterations)}\n")
            self.result_text.append("Iteration steps:")
            for i, step in enumerate(iterations[-10:], 1):  # Show last 10 iterations
                self.result_text.append(f"Step {i}: {step}")

        except Exception as e:
            self.result_text.setText(f"Error: {str(e)}")

class FullyFunctionalBrowser(QMainWindow):
    def __init__(self):
        super().__init__()

        # Track split view state
        self.split_view_active = False

        # Create main widget and layout
        self.main_widget = QWidget()
        self.setCentralWidget(self.main_widget)
        self.main_layout = QVBoxLayout()
        self.main_widget.setLayout(self.main_layout)

        # Configure browser profile for clipboard support
        self.setup_browser_profile()

        # 1. Setup the Chromium Web Engine
        self.browser = QWebEngineView()
        self.browser.setUrl(QUrl("https://chatgpt.com"))

        # Enable clipboard access
        self.enable_clipboard_support()

        # 2. Create the bisection view (hidden initially)
        self.bisection_view = BisectionView()

        # 3. Create splitter for split view
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.addWidget(self.browser)
        self.splitter.addWidget(self.bisection_view)
        screen = QApplication.primaryScreen()
        geometry = screen.availableGeometry()

        width = geometry.width()
        height = geometry.height()

        self.resize(int(width * 0.8), int(height * 0.8)) # Initial sizes
        self.splitter.hide()

        # 4. Add widgets to layout
        self.main_layout.addWidget(self.splitter)
        self.main_layout.addWidget(self.browser)

        # Initially show browser only
        self.splitter.hide()
        self.browser.show()

        # 5. Window Configurations
        self.setWindowTitle("Calculator")
        self.resize(900, 700)

        # 6. Create Navigation Toolbar
        self.create_toolbar()

        # 7. Progress Bar & Status Bar
        self.create_status_bar()

        # 8. Setup listeners
        self.setup_listeners()

        # 9. Setup keyboard shortcut for Ctrl+M
        self.setup_shortcuts()

    def setup_browser_profile(self):
        """Configure browser profile for better compatibility"""
        profile = QWebEngineProfile.defaultProfile()

        # Enable persistent storage
        profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.DiskHttpCache)

        # Set user agent to match modern Chrome
        profile.setHttpUserAgent(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )

    def enable_clipboard_support(self):
        """Enable clipboard permissions for the web engine"""
        # Enable JavaScript clipboard API
        settings = self.browser.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanAccessClipboard, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanPaste, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)

        # Get the page and enable clipboard permissions
        page = self.browser.page()
        if page:
            page.featurePermissionRequested.connect(self.handle_permission_request)

    def handle_permission_request(self, url, feature):
        """Handle permission requests from web pages"""
        # Grant clipboard permissions
        if feature == QWebEnginePage.Feature.ClipboardReadWrite:
            page = self.browser.page()
            if page:
                page.setFeaturePermission(
                    url,
                    feature,
                    QWebEnginePage.PermissionPolicy.PermissionGrantedByUser
                )
            return True

        # Grant other common permissions
        if feature in [
            QWebEnginePage.Feature.Notifications,
            QWebEnginePage.Feature.Geolocation,
            QWebEnginePage.Feature.MediaAudioCapture,
            QWebEnginePage.Feature.MediaVideoCapture,
            QWebEnginePage.Feature.MediaAudioVideoCapture
        ]:
            page = self.browser.page()
            if page:
                page.setFeaturePermission(
                    url,
                    feature,
                    QWebEnginePage.PermissionPolicy.PermissionGrantedByUser
                )
            return True

        return False

    def create_toolbar(self):
        navbar = QToolBar("Navigation")
        self.addToolBar(navbar)

        # Back Button
        back_btn = QAction("◀", self)
        back_btn.setToolTip("Back")
        back_btn.triggered.connect(self.browser.back)
        navbar.addAction(back_btn)

        # Forward Button
        forward_btn = QAction("▶", self)
        forward_btn.setToolTip("Forward")
        forward_btn.triggered.connect(self.browser.forward)
        navbar.addAction(forward_btn)

        # Reload Button
        reload_btn = QAction("🔄", self)
        reload_btn.setToolTip("Reload")
        reload_btn.triggered.connect(self.browser.reload)
        navbar.addAction(reload_btn)

        # Home Button
        home_btn = QAction("🏠", self)
        home_btn.setToolTip("Home")
        home_btn.triggered.connect(self.navigate_home)
        navbar.addAction(home_btn)

        navbar.addSeparator()

        # Copy Button (manual fallback)
        copy_btn = QAction("📋", self)
        copy_btn.setToolTip("Copy Selected Text")
        copy_btn.triggered.connect(self.copy_selected_text)
        navbar.addAction(copy_btn)

        navbar.addSeparator()

        # Toggle Split View Button
        self.split_btn = QAction("📊", self)
        self.split_btn.setToolTip("Toggle Bisection View (Ctrl+M)")
        self.split_btn.triggered.connect(self.toggle_split_view)
        navbar.addAction(self.split_btn)

        navbar.addSeparator()

        # URL Address Bar
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Enter URL...")
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        navbar.addWidget(self.url_bar)

    def create_status_bar(self):
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximumHeight(15)
        self.progress_bar.setMaximumWidth(150)

        self.setStatusBar(QStatusBar(self))
        self.statusBar().addPermanentWidget(self.progress_bar)

    def setup_listeners(self):
        self.browser.urlChanged.connect(self.update_url_bar)
        self.browser.loadProgress.connect(self.progress_bar.setValue)
        self.browser.loadFinished.connect(self.handle_load_finished)

    def setup_shortcuts(self):
        # Ctrl+M shortcut for toggle
        shortcut = QShortcut(QKeySequence("Ctrl+M"), self)
        shortcut.activated.connect(self.toggle_split_view)

        # Ctrl+C shortcut for copy
        copy_shortcut = QShortcut(QKeySequence("Ctrl+C"), self)
        copy_shortcut.activated.connect(self.copy_selected_text)

    def copy_selected_text(self):
        """Manually copy selected text to clipboard"""
        # Execute JavaScript to get selected text and copy it
        js_code = """
        (function() {
            const selection = window.getSelection();
            if (selection.toString().length > 0) {
                // Try using the clipboard API first
                if (navigator.clipboard && navigator.clipboard.writeText) {
                    navigator.clipboard.writeText(selection.toString()).then(() => {
                        console.log('Text copied successfully');
                    }).catch(err => {
                        console.error('Failed to copy text: ', err);
                    });
                } else {
                    // Fallback: use execCommand
                    document.execCommand('copy');
                }
                return selection.toString();
            }
            return '';
        })();
        """

        self.browser.page().runJavaScript(js_code, self.handle_copy_result)

    def handle_copy_result(self, result):
        """Handle the result of copy operation"""
        if result and len(result) > 0:
            self.statusBar().showMessage(f"Copied: {result[:50]}...", 2000)
        else:
            self.statusBar().showMessage("No text selected to copy", 2000)

    def toggle_split_view(self):
        self.split_view_active = not self.split_view_active

        if self.split_view_active:
            # Show split view with browser and bisection
            self.browser.hide()
            self.splitter.show()
            self.split_btn.setText("🌐")  # Change icon to indicate toggle back
            self.statusBar().showMessage("Bisection Method View Active - Press Ctrl+M to toggle back", 3000)
        else:
            # Show only browser
            self.splitter.hide()
            self.browser.show()
            self.split_btn.setText("📊")  # Change back to original icon
            self.statusBar().showMessage("Browser View Active", 3000)

    def navigate_home(self):
        self.browser.setUrl(QUrl("https://chatgpt.com"))

    def navigate_to_url(self):
        url = self.url_bar.text()
        if not url.startswith("http://") and not url.startswith("https://"):
            url = "https://" + url
        self.browser.setUrl(QUrl(url))

    def update_url_bar(self, qurl):
        self.url_bar.setText(qurl.toString())

    def handle_load_finished(self, success):
        if success:
            self.progress_bar.setValue(0)
            self.setWindowTitle("Calculator")

            # Inject JavaScript to improve clipboard functionality
            self.inject_clipboard_script()

    def inject_clipboard_script(self):
        """Inject JavaScript to enhance clipboard support"""
        js_code = """
        // Override clipboard methods to ensure they work
        (function() {
            // Ensure copy buttons work
            document.addEventListener('click', function(e) {
                const target = e.target.closest('button');
                if (target && (target.textContent.includes('Copy') ||
                              target.getAttribute('aria-label')?.includes('Copy'))) {
                    // Let the event propagate naturally
                    console.log('Copy button clicked');
                }
            }, true);

            // Override writeText if needed
            if (navigator.clipboard && navigator.clipboard.writeText) {
                const originalWriteText = navigator.clipboard.writeText.bind(navigator.clipboard);
                navigator.clipboard.writeText = function(text) {
                    console.log('Clipboard writeText called with:', text.substring(0, 50));
                    return originalWriteText(text);
                };
            }

            console.log('Clipboard enhancement script injected');
        })();
        """

        self.browser.page().runJavaScript(js_code)

if __name__ == "__main__":
    # Enable High DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    window = FullyFunctionalBrowser()
    window.show()

    sys.exit(app.exec())