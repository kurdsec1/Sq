package uz.alien.easychaquopy.activity

import android.content.Intent
import android.os.Bundle
import android.widget.Button
import androidx.appcompat.app.AppCompatActivity
import uz.alien.easychaquopy.R

class MainActivity : AppCompatActivity() {
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        
        // Direkt SQLi tarayıcıya git
        val btnStartScanner = findViewById<Button>(R.id.btn_start_scanner)
        btnStartScanner.setOnClickListener {
            val intent = Intent(this, SQLMapActivity::class.java)
            startActivity(intent)
        }
    }
}
