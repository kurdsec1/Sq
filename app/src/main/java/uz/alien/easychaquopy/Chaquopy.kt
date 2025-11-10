package uz.alien.easychaquopy

import android.app.Application
import android.util.Log
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform

class Chaquopy : Application() {
    
    companion object {
        const val TAG = "ChaquopyApp"
    }
    
    override fun onCreate() {
        super.onCreate()
        
        Log.d(TAG, "Chaquopy Application started")
        
        // Initialize Python environment
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(this))
            Log.d(TAG, "Python environment initialized")
        }
    }
}