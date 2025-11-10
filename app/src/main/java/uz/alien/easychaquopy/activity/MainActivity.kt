package uz.alien.easychaquopy.activity

import android.content.Intent
import android.os.Bundle
import android.util.Log
import android.widget.Button
import androidx.appcompat.app.AppCompatActivity
import uz.alien.easychaquopy.R

class MainActivity : AppCompatActivity() {
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        
        Log.d("MainActivity", "MainActivity created")
        
        setupButtons()
    }
    
    private fun setupButtons() {
        val btnSqlmapGui = findViewById<Button>(R.id.btn_sqlmap_gui)
        btnSqlmapGui.setOnClickListener {
            Log.d("MainActivity", "SQLMap GUI button clicked")
            val intent = Intent(this, SQLMapActivity::class.java)
            startActivity(intent)
        }
    }
}