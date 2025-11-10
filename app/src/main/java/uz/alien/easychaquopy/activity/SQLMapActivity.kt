package uz.alien.easychaquopy.activity

import android.annotation.SuppressLint
import android.os.Bundle
import android.util.Log
import android.webkit.WebChromeClient
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.appcompat.app.AppCompatActivity
import com.chaquo.python.Python
import kotlinx.coroutines.*
import uz.alien.easychaquopy.R

class SQLMapActivity : AppCompatActivity() {
    
    private lateinit var webView: WebView
    private var serverJob: Job? = null
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_sqlmap)
        
        webView = findViewById(R.id.webview)
        setupWebView()
        startPythonServer()
    }
    
    @SuppressLint("SetJavaScriptEnabled")
    private fun setupWebView() {
        webView.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            loadWithOverviewMode = true
            useWideViewPort = true
            builtInZoomControls = false
            displayZoomControls = false
            setSupportZoom(true)
            cacheMode = WebSettings.LOAD_NO_CACHE
            allowFileAccess = true
            allowContentAccess = true
            mixedContentMode = WebSettings.MIXED_CONTENT_ALWAYS_ALLOW
        }
        
        webView.webViewClient = object : WebViewClient() {
            override fun onPageFinished(view: WebView?, url: String?) {
                super.onPageFinished(view, url)
                Log.d("SQLMapActivity", "Page loaded: $url")
            }
            
            override fun onReceivedError(view: WebView?, errorCode: Int, description: String?, failingUrl: String?) {
                super.onReceivedError(view, errorCode, description, failingUrl)
                Log.e("SQLMapActivity", "WebView error: $errorCode - $description for URL: $failingUrl")
            }
        }
        
        webView.webChromeClient = WebChromeClient()
    }
    
    private fun startPythonServer() {
        serverJob = CoroutineScope(Dispatchers.IO).launch {
            try {
                val python = Python.getInstance()
                
                Log.d("SQLMapActivity", "Starting Python Flask server...")
                
                // Start Flask server using flask_runner module
                val flaskRunner = python.getModule("flask_runner")
                val result = flaskRunner.callAttr("run_server")
                
                Log.d("SQLMapActivity", "Flask server started: $result")
                
                // Wait for server to start
                delay(2000)
                
                // Load the web interface
                withContext(Dispatchers.Main) {
                    val url = "http://127.0.0.1:5000"
                    Log.d("SQLMapActivity", "Loading web interface: $url")
                    webView.loadUrl(url)
                }
                
            } catch (e: Exception) {
                Log.e("SQLMapActivity", "Failed to start Python server", e)
                withContext(Dispatchers.Main) {
                    webView.loadData(
                        "<html><body><h1>Sunucu başlatılamadı</h1><p>Hata: ${e.message}</p></body></html>",
                        "text/html",
                        "UTF-8"
                    )
                }
            }
        }
    }
    
    override fun onDestroy() {
        super.onDestroy()
        serverJob?.cancel()
        
        try {
            val python = Python.getInstance()
            val serverModule = python.getModule("sqlmap_server")
            serverModule.callAttr("stop_server")
            Log.d("SQLMapActivity", "Python server stopped")
        } catch (e: Exception) {
            Log.e("SQLMapActivity", "Error stopping server", e)
        }
    }
    
    override fun onBackPressed() {
        if (webView.canGoBack()) {
            webView.goBack()
        } else {
            super.onBackPressed()
        }
    }
}