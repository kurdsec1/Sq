package uz.alien.easychaquopy.activity

import android.annotation.SuppressLint
import android.os.Bundle
import android.util.Log
import android.webkit.WebChromeClient
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import kotlinx.coroutines.*
import uz.alien.easychaquopy.R

class SQLMapActivity : AppCompatActivity() {
    
    private lateinit var webView: WebView
    private var serverJob: Job? = null
    private val TAG = "SQLMapActivity"
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_sqlmap)
        
        webView = findViewById(R.id.webview)
        setupWebView()
        
        // Python başlat
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(this))
        }
        
        startFlaskServer()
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
                Log.d(TAG, "Page loaded: $url")
            }
            
            override fun onReceivedError(view: WebView?, errorCode: Int, description: String?, failingUrl: String?) {
                super.onReceivedError(view, errorCode, description, failingUrl)
                Log.e(TAG, "WebView error: $errorCode - $description")
            }
        }
        
        webView.webChromeClient = WebChromeClient()
    }
    
    private fun startFlaskServer() {
        serverJob = CoroutineScope(Dispatchers.IO).launch {
            try {
                Log.d(TAG, "Starting Flask server...")
                
                val python = Python.getInstance()
                val mainModule = python.getModule("main")
                
                withContext(Dispatchers.Main) {
                    Toast.makeText(this@SQLMapActivity, "Sunucu başlatılıyor...", Toast.LENGTH_SHORT).show()
                }
                
                // Flask server'ı arka planda çalıştır
                launch {
                    try {
                        mainModule.callAttr("run")
                    } catch (e: Exception) {
                        Log.e(TAG, "Flask server error", e)
                    }
                }
                
                // Sunucunun başlaması için bekle
                delay(3000)
                
                // Web arayüzünü yükle
                withContext(Dispatchers.Main) {
                    val url = "http://127.0.0.1:8001/"
                    Log.d(TAG, "Loading: $url")
                    webView.loadUrl(url)
                    Toast.makeText(this@SQLMapActivity, "Sunucu başlatıldı!", Toast.LENGTH_SHORT).show()
                }
                
            } catch (e: Exception) {
                Log.e(TAG, "Server start failed", e)
                withContext(Dispatchers.Main) {
                    webView.loadData(
                        "<html><body style='padding:20px;font-family:sans-serif;'><h2>❌ Sunucu Başlatılamadı</h2><p>Hata: ${e.message}</p><p>Stack trace:</p><pre>${e.stackTraceToString()}</pre></body></html>",
                        "text/html",
                        "UTF-8"
                    )
                    Toast.makeText(this@SQLMapActivity, "Hata: ${e.message}", Toast.LENGTH_LONG).show()
                }
            }
        }
    }
    
    override fun onDestroy() {
        super.onDestroy()
        serverJob?.cancel()
        Log.d(TAG, "Activity destroyed")
    }
    
    override fun onBackPressed() {
        if (webView.canGoBack()) {
            webView.goBack()
        } else {
            super.onBackPressed()
        }
    }
}
