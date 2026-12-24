#!/usr/bin/env python3
"""
My Habits — Complete Offline Android Project Generator
======================================================
Generates the full Android Studio project (Kotlin, Jetpack Compose,
Material 3, Room, Glance-compatible native AppWidget, Unit Tests,
GitHub Actions workflow, and README.md).

Usage:
    python3 generate_my_habits.py
    cd MyHabits
    gradle wrapper   # (if you want to regenerate gradlew binaries locally)
"""

import os
from pathlib import Path

ROOT = Path("MyHabits")

FILES: dict[str, str] = {}

# ---------------------------------------------------------------------------
# 1. GRADLE CONFIGURATION & WRAPPER METADATA
# ---------------------------------------------------------------------------

FILES["settings.gradle.kts"] = """pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "MyHabits"
include(":app")
"""

FILES["build.gradle.kts"] = """plugins {
    id("com.android.application") version "8.5.2" apply false
    id("org.jetbrains.kotlin.android") version "2.0.0" apply false
    id("org.jetbrains.kotlin.plugin.compose") version "2.0.0" apply false
    id("com.google.devtools.ksp") version "2.0.0-1.0.24" apply false
}
"""

FILES["gradle.properties"] = """org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
kotlin.code.style=official
android.nonTransitiveRClass=true
"""

FILES["gradle/wrapper/gradle-wrapper.properties"] = """distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\\://services.gradle.org/distributions/gradle-8.7-bin.zip
networkTimeout=10000
validateDistributionUrl=true
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
"""

FILES["app/build.gradle.kts"] = """import java.io.FileInputStream
import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
    id("com.google.devtools.ksp")
}

val keystorePropertiesFile = rootProject.file("keystore.properties")
val keystoreProperties = Properties()
if (keystorePropertiesFile.exists()) {
    keystoreProperties.load(FileInputStream(keystorePropertiesFile))
}

android {
    namespace = "com.myhabits.app"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.myhabits.app"
        minSdk = 26
        targetSdk = 34
        versionCode = 1
        versionName = "1.0.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        vectorDrawables {
            useSupportLibrary = true
        }
    }

    signingConfigs {
        create("release") {
            val storeFilePath = System.getenv("KEYSTORE_FILE") ?: keystoreProperties.getProperty("storeFile")
            if (storeFilePath != null && file(storeFilePath).exists()) {
                storeFile = file(storeFilePath)
                storePassword = System.getenv("KEYSTORE_PASSWORD") ?: keystoreProperties.getProperty("storePassword")
                keyAlias = System.getenv("KEY_ALIAS") ?: keystoreProperties.getProperty("keyAlias")
                keyPassword = System.getenv("KEY_PASSWORD") ?: keystoreProperties.getProperty("keyPassword")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
            val releaseConfig = signingConfigs.getByName("release")
            if (releaseConfig.storeFile != null) {
                signingConfig = releaseConfig
            }
        }
        debug {
            applicationIdSuffix = ".debug"
            isDebuggable = true
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    buildFeatures {
        compose = true
    }

    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
    }
}

dependencies {
    val composeBom = platform("androidx.compose:compose-bom:2024.09.00")
    implementation(composeBom)
    androidTestImplementation(composeBom)

    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.5")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.8.5")
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.8.5")
    implementation("androidx.activity:activity-compose:1.9.2")

    // Compose UI & Material 3
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-graphics")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.material:material-icons-extended")
    debugImplementation("androidx.compose.ui:ui-tooling")

    // Navigation Compose
    implementation("androidx.navigation:navigation-compose:2.8.1")

    // Room Database (offline persistence)
    val roomVersion = "2.6.1"
    implementation("androidx.room:room-runtime:$roomVersion")
    implementation("androidx.room:room-ktx:$roomVersion")
    ksp("androidx.room:room-compiler:$roomVersion")

    // Coroutines
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.8.1")

    // Unit Testing
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.jetbrains.kotlinx:kotlinx-coroutines-test:1.8.1")
    testImplementation("androidx.room:room-testing:$roomVersion")
}
"""

FILES["app/proguard-rules.pro"] = """# Keep Room entities & DAOs
-keep class com.myhabits.app.data.entity.** { *; }
-keep class com.myhabits.app.data.dao.** { *; }
"""

# ---------------------------------------------------------------------------
# 2. ANDROID MANIFEST & RESOURCES
# ---------------------------------------------------------------------------

FILES["app/src/main/AndroidManifest.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <!-- Completely offline app: NO INTERNET permission -->

    <application
        android:name=".MyHabitsApp"
        android:allowBackup="false"
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:supportsRtl="true"
        android:theme="@style/Theme.MyHabits">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:theme="@style/Theme.MyHabits"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <!-- Native Android Home Screen Widget -->
        <receiver
            android:name=".widget.HabitsWidgetReceiver"
            android:exported="true"
            android:label="@string/widget_name">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
                <action android:name="com.myhabits.app.ACTION_TOGGLE_HABIT" />
                <action android:name="android.intent.action.DATE_CHANGED" />
                <action android:name="android.intent.action.TIME_SET" />
                <action android:name="android.intent.action.TIMEZONE_CHANGED" />
            </intent-filter>
            <meta-data
                android:name="android.appwidget.provider"
                android:resource="@xml/habits_widget_info" />
        </receiver>

        <service
            android:name=".widget.HabitsWidgetService"
            android:exported="false"
            android:permission="android.permission.BIND_REMOTEVIEWS" />

    </application>
</manifest>
"""

FILES["app/src/main/res/values/strings.xml"] = """<resources>
    <string name="app_name">My Habits</string>
    <string name="widget_name">My Habits — Today</string>
    <string name="widget_empty">No habits scheduled for today.</string>
</resources>
"""

FILES["app/src/main/res/values/themes.xml"] = """<resources>
    <style name="Theme.MyHabits" parent="android:Theme.Material.NoActionBar">
        <item name="android:windowBackground">#000000</item>
        <item name="android:statusBarColor">#000000</item>
        <item name="android:navigationBarColor">#000000</item>
    </style>
</resources>
"""

FILES["app/src/main/res/drawable/ic_launcher_background.xml"] = """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#0E0E0E"
        android:pathData="M0,0h108v108h-108z" />
</vector>
"""

FILES["app/src/main/res/drawable/ic_launcher_foreground.xml"] = """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <!-- Minimalist circle outline -->
    <path
        android:fillColor="#00000000"
        android:strokeColor="#2ECC71"
        android:strokeWidth="6"
        android:pathData="M54,28A26,26 0,1 1,53.99 28Z" />
    <!-- Crisp checkmark -->
    <path
        android:fillColor="#00000000"
        android:strokeColor="#FFFFFF"
        android:strokeWidth="6"
        android:strokeLineCap="round"
        android:strokeLineJoin="round"
        android:pathData="M42,54L50,62L66,44" />
</vector>
"""

FILES["app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
"""

FILES["app/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
"""

# Widget layouts & metadata
FILES["app/src/main/res/xml/habits_widget_info.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:description="@string/widget_name"
    android:initialLayout="@layout/widget_habits"
    android:minWidth="250dp"
    android:minHeight="140dp"
    android:previewLayout="@layout/widget_habits"
    android:resizeMode="horizontal|vertical"
    android:targetCellWidth="4"
    android:targetCellHeight="3"
    android:updatePeriodMillis="1800000"
    android:widgetCategory="home_screen" />
"""

FILES["app/src/main/res/drawable/widget_bg.xml"] = """<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#121212" />
    <corners android:radius="20dp" />
    <stroke android:width="1dp" android:color="#242424" />
</shape>
"""

FILES["app/src/main/res/drawable/widget_card_bg.xml"] = """<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#1C1C1E" />
    <corners android:radius="14dp" />
</shape>
"""

FILES["app/src/main/res/drawable/widget_circle_incomplete.xml"] = """<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="oval">
    <stroke android:width="2dp" android:color="#48484A" />
    <solid android:color="#00000000" />
</shape>
"""

FILES["app/src/main/res/drawable/widget_circle_partial.xml"] = """<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="oval">
    <stroke android:width="2dp" android:color="#FF9F0A" />
    <solid android:color="#33FF9F0A" />
</shape>
"""

FILES["app/src/main/res/drawable/widget_circle_done.xml"] = """<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="oval">
    <solid android:color="#2ECC71" />
</shape>
"""

FILES["app/src/main/res/layout/widget_habits.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@drawable/widget_bg"
    android:orientation="vertical"
    android:padding="14dp">

    <LinearLayout
        android:id="@+id/widget_header"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="center_vertical"
        android:orientation="horizontal"
        android:paddingBottom="10dp">

        <TextView
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:text="My Habits"
            android:textColor="#FFFFFF"
            android:textSize="16sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/widget_date"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="Today"
            android:textColor="#8E8E93"
            android:textSize="12sp" />
    </LinearLayout>

    <ListView
        android:id="@+id/widget_list"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:divider="#00000000"
        android:dividerHeight="8dp" />

    <TextView
        android:id="@+id/widget_empty"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:gravity="center"
        android:text="@string/widget_empty"
        android:textColor="#8E8E93"
        android:textSize="13sp"
        android:visibility="gone" />
</LinearLayout>
"""

FILES["app/src/main/res/layout/widget_habit_item.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_item_root"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:background="@drawable/widget_card_bg"
    android:gravity="center_vertical"
    android:minHeight="48dp"
    android:orientation="horizontal"
    android:paddingStart="12dp"
    android:paddingTop="8dp"
    android:paddingEnd="12dp"
    android:paddingBottom="8dp">

    <TextView
        android:id="@+id/widget_item_emoji"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_marginEnd="10dp"
        android:text="🔥"
        android:textSize="18sp" />

    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:orientation="vertical">

        <TextView
            android:id="@+id/widget_item_name"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:ellipsize="end"
            android:maxLines="1"
            android:text="Habit"
            android:textColor="#FFFFFF"
            android:textSize="14sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/widget_item_progress"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="0/10"
            android:textColor="#FF9F0A"
            android:textSize="11sp"
            android:visibility="gone" />
    </LinearLayout>

    <FrameLayout
        android:id="@+id/widget_item_check_container"
        android:layout_width="32dp"
        android:layout_height="32dp"
        android:background="@drawable/widget_circle_incomplete">

        <TextView
            android:id="@+id/widget_item_check_text"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:gravity="center"
            android:text=""
            android:textColor="#000000"
            android:textSize="13sp"
            android:textStyle="bold" />
    </FrameLayout>
</LinearLayout>
"""

# ---------------------------------------------------------------------------
# 3. APPLICATION & THEME
# ---------------------------------------------------------------------------

FILES["app/src/main/java/com/myhabits/app/MyHabitsApp.kt"] = """package com.myhabits.app

import android.app.Application
import com.myhabits.app.data.local.AppDatabase
import com.myhabits.app.data.repository.HabitRepository
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch

class MyHabitsApp : Application() {
    private val appScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    val database: AppDatabase by lazy { AppDatabase.getInstance(this) }
    val repository: HabitRepository by lazy { HabitRepository(database, this) }

    override fun onCreate() {
        super.onCreate()
        // Seed starter habits strictly once on first installation
        appScope.launch {
            repository.seedStarterHabitsIfFirstRun()
        }
    }
}
"""

FILES["app/src/main/java/com/myhabits/app/ui/theme/Theme.kt"] = """package com.myhabits.app.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

// Strict minimalist dark palette
object HabitColors {
    val Background = Color(0xFF000000)
    val Surface = Color(0xFF141416)
    val Card = Color(0xFF1C1C1E)
    val CardElevated = Color(0xFF262629)
    val Divider = Color(0xFF2C2C2E)
    val TextPrimary = Color(0xFFFFFFFF)
    val TextSecondary = Color(0xFF8E8E93)
    val TextMuted = Color(0xFF636366)
    val Green = Color(0xFF2ECC71)
    val GreenDim = Color(0xFF1B5E38)
    val GreenMid = Color(0xFF259A55)
    val Orange = Color(0xFFFF9F0A)
    val OrangeDim = Color(0xFF33FF9F0A)
    val Red = Color(0xFFFF453A)
    val HeatmapEmpty = Color(0xFF242426)
}

private val DarkColorScheme = darkColorScheme(
    primary = HabitColors.Green,
    onPrimary = Color.Black,
    secondary = HabitColors.Orange,
    onSecondary = Color.Black,
    background = HabitColors.Background,
    onBackground = HabitColors.TextPrimary,
    surface = HabitColors.Surface,
    onSurface = HabitColors.TextPrimary,
    surfaceVariant = HabitColors.Card,
    onSurfaceVariant = HabitColors.TextSecondary,
    error = HabitColors.Red,
    outline = HabitColors.Divider
)

private val AppTypography = Typography(
    headlineMedium = TextStyle(
        fontSize = 26.sp,
        fontWeight = FontWeight.Bold,
        color = HabitColors.TextPrimary,
        letterSpacing = (-0.5).sp
    ),
    titleLarge = TextStyle(
        fontSize = 20.sp,
        fontWeight = FontWeight.SemiBold,
        color = HabitColors.TextPrimary
    ),
    titleMedium = TextStyle(
        fontSize = 16.sp,
        fontWeight = FontWeight.SemiBold,
        color = HabitColors.TextPrimary
    ),
    bodyMedium = TextStyle(
        fontSize = 14.sp,
        fontWeight = FontWeight.Normal,
        color = HabitColors.TextSecondary
    ),
    labelMedium = TextStyle(
        fontSize = 12.sp,
        fontWeight = FontWeight.Medium,
        color = HabitColors.TextSecondary
    )
)

@Composable
fun MyHabitsTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = DarkColorScheme,
        typography = AppTypography,
        content = content
    )
}
"""

# ---------------------------------------------------------------------------
# 4. DOMAIN MODELS & STRICT STREAK / STATS ENGINE
# ---------------------------------------------------------------------------

FILES["app/src/main/java/com/myhabits/app/domain/model/HabitModels.kt"] = """package com.myhabits.app.domain.model

import java.time.DayOfWeek
import java.time.LocalDate

enum class HabitType {
    CHECKBOX,
    NUMERICAL
}

enum class ScheduleType {
    DAILY,
    SELECTED_WEEKDAYS,
    WEEKLY_TARGET
}

enum class SortMode {
    INCOMPLETE_FIRST,
    MANUAL
}

enum class StatsPeriod {
    THIS_WEEK,
    THIS_MONTH,
    ALL_TIME
}

data class HabitDomain(
    val id: Long = 0L,
    val name: String,
    val emoji: String,
    val type: HabitType,
    val numericalTarget: Int = 1,
    val scheduleType: ScheduleType,
    val selectedWeekdays: Set<DayOfWeek> = emptySet(),
    val weeklyTarget: Int = 1,
    val createdDate: LocalDate = LocalDate.now(),
    val sortOrder: Int = 0
) {
    fun effectiveTarget(): Int = if (type == HabitType.CHECKBOX) 1 else numericalTarget.coerceAtLeast(1)

    fun isScheduledOn(date: LocalDate): Boolean {
        return when (scheduleType) {
            ScheduleType.DAILY -> true
            ScheduleType.SELECTED_WEEKDAYS -> selectedWeekdays.contains(date.dayOfWeek)
            ScheduleType.WEEKLY_TARGET -> true
        }
    }
}

data class HabitStats(
    val currentStreak: Int,
    val bestStreak: Int,
    val totalCompletions: Int,
    val completionRate: Float // 0f..1f
)

data class HabitDayItem(
    val habit: HabitDomain,
    val date: LocalDate,
    val progress: Int,
    val target: Int,
    val isCompleted: Boolean,
    val currentStreak: Int,
    val weeklyCompletedDays: Int = 0
)
"""

FILES["app/src/main/java/com/myhabits/app/domain/streak/StreakCalculator.kt"] = """package com.myhabits.app.domain.streak

import com.myhabits.app.domain.model.HabitDomain
import com.myhabits.app.domain.model.HabitStats
import com.myhabits.app.domain.model.ScheduleType
import com.myhabits.app.domain.model.StatsPeriod
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.temporal.TemporalAdjusters

/**
 * Pure, deterministic streak & completion rate engine.
 * Calculates strictly from stored activity records — never from cached counters.
 * No streak freezes or protection.
 */
object StreakCalculator {

    fun calculateStats(
        habit: HabitDomain,
        progressByDate: Map<LocalDate, Int>,
        today: LocalDate = LocalDate.now(),
        period: StatsPeriod = StatsPeriod.ALL_TIME
    ): HabitStats {
        val target = habit.effectiveTarget()
        val completedDates = progressByDate.filterValues { it >= target }.keys

        val (currentStreak, bestStreak) = when (habit.scheduleType) {
            ScheduleType.DAILY, ScheduleType.SELECTED_WEEKDAYS -> {
                calculateDayBasedStreaks(habit, completedDates, today)
            }
            ScheduleType.WEEKLY_TARGET -> {
                calculateWeeklyStreaks(habit, completedDates, today)
            }
        }

        val rangeStart = when (period) {
            StatsPeriod.THIS_WEEK -> today.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))
            StatsPeriod.THIS_MONTH -> today.withDayOfMonth(1)
            StatsPeriod.ALL_TIME -> minOf(
                habit.createdDate,
                progressByDate.keys.minOrNull() ?: habit.createdDate
            )
        }
        val effectiveStart = if (rangeStart.isAfter(today)) today else rangeStart

        val totalCompletions = completedDates.count { !it.isBefore(effectiveStart) && !it.isAfter(today) }

        val completionRate = when (habit.scheduleType) {
            ScheduleType.DAILY, ScheduleType.SELECTED_WEEKDAYS -> {
                var scheduled = 0
                var completed = 0
                var cursor = effectiveStart
                while (!cursor.isAfter(today)) {
                    if (habit.isScheduledOn(cursor)) {
                        scheduled++
                        if (completedDates.contains(cursor)) completed++
                    }
                    cursor = cursor.plusDays(1)
                }
                if (scheduled == 0) 0f else completed.toFloat() / scheduled.toFloat()
            }
            ScheduleType.WEEKLY_TARGET -> {
                var weekStart = effectiveStart.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))
                val currentWeekStart = today.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))
                var totalWeeks = 0
                var successfulWeeks = 0
                while (!weekStart.isAfter(currentWeekStart)) {
                    val weekEnd = weekStart.plusDays(6)
                    val daysDone = completedDates.count { !it.isBefore(weekStart) && !it.isAfter(weekEnd) }
                    if (weekStart == currentWeekStart) {
                        if (daysDone >= habit.weeklyTarget) {
                            totalWeeks++
                            successfulWeeks++
                        }
                    } else {
                        totalWeeks++
                        if (daysDone >= habit.weeklyTarget) successfulWeeks++
                    }
                    weekStart = weekStart.plusWeeks(1)
                }
                if (totalWeeks == 0) 0f else successfulWeeks.toFloat() / totalWeeks.toFloat()
            }
        }

        return HabitStats(
            currentStreak = currentStreak,
            bestStreak = bestStreak,
            totalCompletions = totalCompletions,
            completionRate = completionRate.coerceIn(0f, 1f)
        )
    }

    private fun calculateDayBasedStreaks(
        habit: HabitDomain,
        completedDates: Set<LocalDate>,
        today: LocalDate
    ): Pair<Int, Int> {
        val earliest = minOf(
            habit.createdDate,
            completedDates.minOrNull() ?: habit.createdDate
        )

        // Best streak (scan forward from earliest to today)
        var best = 0
        var running = 0
        var cursor = earliest
        while (!cursor.isAfter(today)) {
            if (habit.isScheduledOn(cursor)) {
                if (completedDates.contains(cursor)) {
                    running++
                    if (running > best) best = running
                } else {
                    running = 0
                }
            }
            cursor = cursor.plusDays(1)
        }

        // Current streak (scan backward from today)
        var current = 0
        var back = today
        var started = false
        while (!back.isBefore(earliest)) {
            if (habit.isScheduledOn(back)) {
                if (completedDates.contains(back)) {
                    current++
                    started = true
                } else {
                    // If today is scheduled but not yet completed, allow streak up through yesterday
                    if (back == today && !started) {
                        back = back.minusDays(1)
                        continue
                    }
                    break
                }
            }
            back = back.minusDays(1)
        }

        return current to best
    }

    private fun calculateWeeklyStreaks(
        habit: HabitDomain,
        completedDates: Set<LocalDate>,
        today: LocalDate
    ): Pair<Int, Int> {
        val earliestDate = minOf(habit.createdDate, completedDates.minOrNull() ?: habit.createdDate)
        val firstWeek = earliestDate.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))
        val currentWeek = today.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))

        // Best streak across weeks
        var best = 0
        var running = 0
        var w = firstWeek
        while (!w.isAfter(currentWeek)) {
            val wEnd = w.plusDays(6)
            val done = completedDates.count { !it.isBefore(w) && !it.isAfter(wEnd) }
            if (done >= habit.weeklyTarget) {
                running++
                if (running > best) best = running
            } else if (w.isBefore(currentWeek)) {
                // Only completed (past) unsuccessful weeks reset streak
                running = 0
            }
            w = w.plusWeeks(1)
        }

        // Current streak (scan backward from currentWeek)
        var current = 0
        var back = currentWeek
        while (!back.isBefore(firstWeek)) {
            val wEnd = back.plusDays(6)
            val done = completedDates.count { !it.isBefore(back) && !it.isAfter(wEnd) }
            if (done >= habit.weeklyTarget) {
                current++
            } else {
                // Unfinished current week doesn't break streak prematurely
                if (back == currentWeek) {
                    back = back.minusWeeks(1)
                    continue
                }
                break
            }
            back = back.minusWeeks(1)
        }

        return current to best
    }

    fun weeklyCompletedCount(
        completedDates: Set<LocalDate>,
        dateInWeek: LocalDate
    ): Int {
        val start = dateInWeek.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))
        val end = start.plusDays(6)
        return completedDates.count { !it.isBefore(start) && !it.isAfter(end) }
    }
}
"""

# ---------------------------------------------------------------------------
# 5. ROOM DATABASE, ENTITIES, DAOs, REPOSITORY
# ---------------------------------------------------------------------------

FILES["app/src/main/java/com/myhabits/app/data/entity/Entities.kt"] = """package com.myhabits.app.data.entity

import androidx.room.Entity
import androidx.room.ForeignKey
import androidx.room.Index
import androidx.room.PrimaryKey
import com.myhabits.app.domain.model.HabitDomain
import com.myhabits.app.domain.model.HabitType
import com.myhabits.app.domain.model.ScheduleType
import com.myhabits.app.domain.model.SortMode
import java.time.DayOfWeek
import java.time.LocalDate

@Entity(tableName = "habits")
data class HabitEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0L,
    val name: String,
    val emoji: String,
    val habitType: String, // CHECKBOX | NUMERICAL
    val numericalTarget: Int,
    val scheduleType: String, // DAILY | SELECTED_WEEKDAYS | WEEKLY_TARGET
    val selectedWeekdays: String, // comma-separated DayOfWeek names
    val weeklyTarget: Int,
    val createdDate: String, // ISO-8601 date-only yyyy-MM-dd
    val sortOrder: Int
) {
    fun toDomain(): HabitDomain = HabitDomain(
        id = id,
        name = name,
        emoji = emoji,
        type = HabitType.valueOf(habitType),
        numericalTarget = numericalTarget,
        scheduleType = ScheduleType.valueOf(scheduleType),
        selectedWeekdays = if (selectedWeekdays.isBlank()) emptySet()
        else selectedWeekdays.split(",").mapNotNull { runCatching { DayOfWeek.valueOf(it) }.getOrNull() }.toSet(),
        weeklyTarget = weeklyTarget,
        createdDate = runCatching { LocalDate.parse(createdDate) }.getOrDefault(LocalDate.now()),
        sortOrder = sortOrder
    )

    companion object {
        fun fromDomain(domain: HabitDomain): HabitEntity = HabitEntity(
            id = domain.id,
            name = domain.name.trim(),
            emoji = domain.emoji.ifBlank { "✅" },
            habitType = domain.type.name,
            numericalTarget = domain.numericalTarget.coerceAtLeast(1),
            scheduleType = domain.scheduleType.name,
            selectedWeekdays = domain.selectedWeekdays.joinToString(",") { it.name },
            weeklyTarget = domain.weeklyTarget.coerceIn(1, 7),
            createdDate = domain.createdDate.toString(),
            sortOrder = domain.sortOrder
        )
    }
}

@Entity(
    tableName = "habit_activity",
    foreignKeys = [
        ForeignKey(
            entity = HabitEntity::class,
            parentColumns = ["id"],
            childColumns = ["habitId"],
            onDelete = ForeignKey.CASCADE
        )
    ],
    indices = [
        Index(value = ["habitId", "date"], unique = true),
        Index(value = ["date"])
    ]
)
data class HabitActivityEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0L,
    val habitId: Long,
    val date: String, // ISO-8601 yyyy-MM-dd
    val progress: Int
)

@Entity(tableName = "app_preferences")
data class AppPreferencesEntity(
    @PrimaryKey val id: Int = 1,
    val sortMode: String = SortMode.INCOMPLETE_FIRST.name,
    val starterSeeded: Boolean = false
)
"""

FILES["app/src/main/java/com/myhabits/app/data/dao/Daos.kt"] = """package com.myhabits.app.data.dao

import androidx.room.Dao
import androidx.room.Delete
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Transaction
import androidx.room.Update
import com.myhabits.app.data.entity.AppPreferencesEntity
import com.myhabits.app.data.entity.HabitActivityEntity
import com.myhabits.app.data.entity.HabitEntity
import kotlinx.coroutines.flow.Flow

@Dao
interface HabitDao {
    @Query("SELECT * FROM habits ORDER BY sortOrder ASC, id ASC")
    fun observeAllHabits(): Flow<List<HabitEntity>>

    @Query("SELECT * FROM habits ORDER BY sortOrder ASC, id ASC")
    suspend fun getAllHabitsSync(): List<HabitEntity>

    @Query("SELECT * FROM habits WHERE id = :id LIMIT 1")
    fun observeHabitById(id: Long): Flow<HabitEntity?>

    @Query("SELECT * FROM habits WHERE id = :id LIMIT 1")
    suspend fun getHabitByIdSync(id: Long): HabitEntity?

    @Query("SELECT COALESCE(MAX(sortOrder), -1) FROM habits")
    suspend fun getMaxSortOrder(): Int

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertHabit(habit: HabitEntity): Long

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertHabits(habits: List<HabitEntity>)

    @Update
    suspend fun updateHabit(habit: HabitEntity)

    @Delete
    suspend fun deleteHabit(habit: HabitEntity)

    @Query("UPDATE habits SET sortOrder = :sortOrder WHERE id = :id")
    suspend fun updateSortOrder(id: Long, sortOrder: Int)

    @Transaction
    suspend fun updateAllSortOrders(orderedIds: List<Long>) {
        orderedIds.forEachIndexed { index, habitId ->
            updateSortOrder(habitId, index)
        }
    }
}

@Dao
interface HabitActivityDao {
    @Query("SELECT * FROM habit_activity")
    fun observeAllActivities(): Flow<List<HabitActivityEntity>>

    @Query("SELECT * FROM habit_activity WHERE habitId = :habitId")
    fun observeActivitiesForHabit(habitId: Long): Flow<List<HabitActivityEntity>>

    @Query("SELECT * FROM habit_activity WHERE date = :date")
    suspend fun getActivitiesForDateSync(date: String): List<HabitActivityEntity>

    @Query("SELECT * FROM habit_activity WHERE habitId = :habitId AND date = :date LIMIT 1")
    suspend fun getActivitySync(habitId: Long, date: String): HabitActivityEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertActivity(activity: HabitActivityEntity)

    @Query("DELETE FROM habit_activity WHERE habitId = :habitId AND date = :date")
    suspend fun deleteActivity(habitId: Long, date: String)
}

@Dao
interface PreferencesDao {
    @Query("SELECT * FROM app_preferences WHERE id = 1 LIMIT 1")
    fun observePreferences(): Flow<AppPreferencesEntity?>

    @Query("SELECT * FROM app_preferences WHERE id = 1 LIMIT 1")
    suspend fun getPreferencesSync(): AppPreferencesEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun savePreferences(prefs: AppPreferencesEntity)
}
"""

FILES["app/src/main/java/com/myhabits/app/data/local/AppDatabase.kt"] = """package com.myhabits.app.data.local

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import com.myhabits.app.data.dao.HabitActivityDao
import com.myhabits.app.data.dao.HabitDao
import com.myhabits.app.data.dao.PreferencesDao
import com.myhabits.app.data.entity.AppPreferencesEntity
import com.myhabits.app.data.entity.HabitActivityEntity
import com.myhabits.app.data.entity.HabitEntity

@Database(
    entities = [
        HabitEntity::class,
        HabitActivityEntity::class,
        AppPreferencesEntity::class
    ],
    version = 1,
    exportSchema = false
)
abstract class AppDatabase : RoomDatabase() {
    abstract fun habitDao(): HabitDao
    abstract fun habitActivityDao(): HabitActivityDao
    abstract fun preferencesDao(): PreferencesDao

    companion object {
        @Volatile
        private var INSTANCE: AppDatabase? = null

        fun getInstance(context: Context): AppDatabase {
            return INSTANCE ?: synchronized(this) {
                INSTANCE ?: Room.databaseBuilder(
                    context.applicationContext,
                    AppDatabase::class.java,
                    "my_habits.db"
                ).build().also { INSTANCE = it }
            }
        }
    }
}
"""

FILES["app/src/main/java/com/myhabits/app/data/repository/HabitRepository.kt"] = """package com.myhabits.app.data.repository

import android.content.Context
import com.myhabits.app.data.entity.AppPreferencesEntity
import com.myhabits.app.data.entity.HabitActivityEntity
import com.myhabits.app.data.entity.HabitEntity
import com.myhabits.app.data.local.AppDatabase
import com.myhabits.app.domain.model.HabitDomain
import com.myhabits.app.domain.model.HabitType
import com.myhabits.app.domain.model.ScheduleType
import com.myhabits.app.domain.model.SortMode
import com.myhabits.app.widget.HabitsWidgetReceiver
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import java.time.LocalDate

class HabitRepository(
    private val db: AppDatabase,
    private val context: Context? = null
) {
    private val habitDao = db.habitDao()
    private val activityDao = db.habitActivityDao()
    private val prefsDao = db.preferencesDao()

    fun observeHabits(): Flow<List<HabitDomain>> =
        habitDao.observeAllHabits().map { list -> list.map { it.toDomain() } }

    fun observeHabit(id: Long): Flow<HabitDomain?> =
        habitDao.observeHabitById(id).map { it?.toDomain() }

    fun observeAllActivities(): Flow<Map<Long, Map<LocalDate, Int>>> =
        activityDao.observeAllActivities().map { rows ->
            rows.groupBy { it.habitId }.mapValues { (_, list) ->
                list.associate { LocalDate.parse(it.date) to it.progress }
            }
        }

    fun observeActivitiesForHabit(habitId: Long): Flow<Map<LocalDate, Int>> =
        activityDao.observeActivitiesForHabit(habitId).map { list ->
            list.associate { LocalDate.parse(it.date) to it.progress }
        }

    fun observeSortMode(): Flow<SortMode> =
        prefsDao.observePreferences().map { prefs ->
            runCatching { SortMode.valueOf(prefs?.sortMode ?: SortMode.INCOMPLETE_FIRST.name) }
                .getOrDefault(SortMode.INCOMPLETE_FIRST)
        }

    suspend fun setSortMode(mode: SortMode) {
        val current = prefsDao.getPreferencesSync() ?: AppPreferencesEntity()
        prefsDao.savePreferences(current.copy(sortMode = mode.name))
    }

    suspend fun seedStarterHabitsIfFirstRun() {
        val prefs = prefsDao.getPreferencesSync()
        if (prefs?.starterSeeded == true) return
        val today = LocalDate.now().toString()
        val starters = listOf(
            HabitEntity(
                name = "Prayer", emoji = "🤲", habitType = HabitType.CHECKBOX.name,
                numericalTarget = 1, scheduleType = ScheduleType.DAILY.name,
                selectedWeekdays = "", weeklyTarget = 1, createdDate = today, sortOrder = 0
            ),
            HabitEntity(
                name = "Exercise", emoji = "💪", habitType = HabitType.CHECKBOX.name,
                numericalTarget = 1, scheduleType = ScheduleType.DAILY.name,
                selectedWeekdays = "", weeklyTarget = 1, createdDate = today, sortOrder = 1
            ),
            HabitEntity(
                name = "Reading", emoji = "📖", habitType = HabitType.CHECKBOX.name,
                numericalTarget = 1, scheduleType = ScheduleType.DAILY.name,
                selectedWeekdays = "", weeklyTarget = 1, createdDate = today, sortOrder = 2
            ),
            HabitEntity(
                name = "Discomfort", emoji = "🔥", habitType = HabitType.NUMERICAL.name,
                numericalTarget = 10, scheduleType = ScheduleType.DAILY.name,
                selectedWeekdays = "", weeklyTarget = 1, createdDate = today, sortOrder = 3
            )
        )
        habitDao.insertHabits(starters)
        prefsDao.savePreferences(
            (prefs ?: AppPreferencesEntity()).copy(starterSeeded = true)
        )
        notifyWidget()
    }

    suspend fun saveHabit(habit: HabitDomain) {
        if (habit.id == 0L) {
            val nextOrder = habitDao.getMaxSortOrder() + 1
            habitDao.insertHabit(HabitEntity.fromDomain(habit.copy(sortOrder = nextOrder)))
        } else {
            habitDao.updateHabit(HabitEntity.fromDomain(habit))
        }
        notifyWidget()
    }

    suspend fun deleteHabit(habit: HabitDomain) {
        habitDao.deleteHabit(HabitEntity.fromDomain(habit))
        notifyWidget()
    }

    suspend fun updateSortOrders(orderedIds: List<Long>) {
        habitDao.updateAllSortOrders(orderedIds)
        notifyWidget()
    }

    /**
     * Toggles a checkbox habit or increments a numerical habit by +1 (capped at target).
     * Blocks modifications on future dates.
     */
    suspend fun tapHabitCompletion(habitId: Long, date: LocalDate) {
        if (date.isAfter(LocalDate.now())) return
        val habit = habitDao.getHabitByIdSync(habitId)?.toDomain() ?: return
        val dateStr = date.toString()
        val existing = activityDao.getActivitySync(habitId, dateStr)
        val currentProgress = existing?.progress ?: 0

        val newProgress = when (habit.type) {
            HabitType.CHECKBOX -> if (currentProgress >= 1) 0 else 1
            HabitType.NUMERICAL -> (currentProgress + 1).coerceAtMost(habit.effectiveTarget())
        }

        if (newProgress == 0) {
            activityDao.deleteActivity(habitId, dateStr)
        } else {
            activityDao.upsertActivity(
                HabitActivityEntity(
                    id = existing?.id ?: 0L,
                    habitId = habitId,
                    date = dateStr,
                    progress = newProgress
                )
            )
        }
        notifyWidget()
    }

    suspend fun decrementHabitProgress(habitId: Long, date: LocalDate) {
        if (date.isAfter(LocalDate.now())) return
        val dateStr = date.toString()
        val existing = activityDao.getActivitySync(habitId, dateStr) ?: return
        val newProgress = (existing.progress - 1).coerceAtLeast(0)
        if (newProgress == 0) {
            activityDao.deleteActivity(habitId, dateStr)
        } else {
            activityDao.upsertActivity(existing.copy(progress = newProgress))
        }
        notifyWidget()
    }

    private fun notifyWidget() {
        context?.let { HabitsWidgetReceiver.refreshAllWidgets(it) }
    }
}
"""

# ---------------------------------------------------------------------------
# 6. NATIVE ANDROID HOME SCREEN WIDGET
# ---------------------------------------------------------------------------

FILES["app/src/main/java/com/myhabits/app/widget/HabitsWidget.kt"] = """package com.myhabits.app.widget

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.view.View
import android.widget.RemoteViews
import android.widget.RemoteViewsService
import com.myhabits.app.MainActivity
import com.myhabits.app.R
import com.myhabits.app.data.local.AppDatabase
import com.myhabits.app.data.repository.HabitRepository
import com.myhabits.app.domain.model.HabitType
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import java.time.LocalDate
import java.time.format.DateTimeFormatter

class HabitsWidgetReceiver : AppWidgetProvider() {

    override fun onUpdate(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetIds: IntArray
    ) {
        appWidgetIds.forEach { id -> updateSingleWidget(context, appWidgetManager, id) }
    }

    override fun onReceive(context: Context, intent: Intent) {
        super.onReceive(context, intent)
        when (intent.action) {
            ACTION_TOGGLE_HABIT -> {
                val habitId = intent.getLongExtra(EXTRA_HABIT_ID, -1L)
                if (habitId > 0L) {
                    val pendingResult = goAsync()
                    CoroutineScope(Dispatchers.IO).launch {
                        try {
                            val db = AppDatabase.getInstance(context)
                            val repo = HabitRepository(db, context)
                            repo.tapHabitCompletion(habitId, LocalDate.now())
                        } finally {
                            pendingResult.finish()
                        }
                    }
                }
            }
            Intent.ACTION_DATE_CHANGED,
            Intent.ACTION_TIME_CHANGED,
            Intent.ACTION_TIMEZONE_CHANGED -> refreshAllWidgets(context)
        }
    }

    companion object {
        const val ACTION_TOGGLE_HABIT = "com.myhabits.app.ACTION_TOGGLE_HABIT"
        const val EXTRA_HABIT_ID = "extra_habit_id"

        fun refreshAllWidgets(context: Context) {
            val manager = AppWidgetManager.getInstance(context)
            val ids = manager.getAppWidgetIds(ComponentName(context, HabitsWidgetReceiver::class.java))
            if (ids.isEmpty()) return
            ids.forEach { updateSingleWidget(context, manager, it) }
            manager.notifyAppWidgetViewDataChanged(ids, R.id.widget_list)
        }

        private fun updateSingleWidget(
            context: Context,
            manager: AppWidgetManager,
            widgetId: Int
        ) {
            val views = RemoteViews(context.packageName, R.layout.widget_habits)
            val dateText = LocalDate.now().format(DateTimeFormatter.ofPattern("EEE, MMM d"))
            views.setTextViewText(R.id.widget_date, dateText)

            // Header opens main app
            val openAppIntent = PendingIntent.getActivity(
                context, 0, Intent(context, MainActivity::class.java),
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            views.setOnClickPendingIntent(R.id.widget_header, openAppIntent)

            // Bind ListView adapter
            val serviceIntent = Intent(context, HabitsWidgetService::class.java)
            views.setRemoteAdapter(R.id.widget_list, serviceIntent)
            views.setEmptyView(R.id.widget_list, R.id.widget_empty)

            // Template for item clicks (toggle/increment directly from widget)
            val toggleIntent = Intent(context, HabitsWidgetReceiver::class.java).apply {
                action = ACTION_TOGGLE_HABIT
            }
            val togglePending = PendingIntent.getBroadcast(
                context, 1, toggleIntent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_MUTABLE
            )
            views.setPendingIntentTemplate(R.id.widget_list, togglePending)

            manager.updateAppWidget(widgetId, views)
        }
    }
}

class HabitsWidgetService : RemoteViewsService() {
    override fun onGetViewFactory(intent: Intent): RemoteViewsFactory =
        HabitsWidgetViewsFactory(applicationContext)
}

private class HabitsWidgetViewsFactory(
    private val context: Context
) : RemoteViewsService.RemoteViewsFactory {

    private data class WidgetRow(
        val id: Long,
        val emoji: String,
        val name: String,
        val isNumerical: Boolean,
        val progress: Int,
        val target: Int
    )

    private var rows: List<WidgetRow> = emptyList()

    override fun onCreate() {}

    override fun onDataSetChanged() {
        val db = AppDatabase.getInstance(context)
        val today = LocalDate.now()
        val todayStr = today.toString()
        runBlocking(Dispatchers.IO) {
            val habits = db.habitDao().getAllHabitsSync().map { it.toDomain() }
                .filter { it.isScheduledOn(today) }
            val activities = db.habitActivityDao().getActivitiesForDateSync(todayStr)
                .associateBy { it.habitId }
            rows = habits.map { habit ->
                WidgetRow(
                    id = habit.id,
                    emoji = habit.emoji,
                    name = habit.name,
                    isNumerical = habit.type == HabitType.NUMERICAL,
                    progress = activities[habit.id]?.progress ?: 0,
                    target = habit.effectiveTarget()
                )
            }
        }
    }

    override fun onDestroy() { rows = emptyList() }
    override fun getCount(): Int = rows.size
    override fun getLoadingView(): RemoteViews? = null
    override fun getViewTypeCount(): Int = 1
    override fun getItemId(position: Int): Long = rows[position].id
    override fun hasStableIds(): Boolean = true

    override fun getViewAt(position: Int): RemoteViews {
        val row = rows[position]
        val rv = RemoteViews(context.packageName, R.layout.widget_habit_item)
        rv.setTextViewText(R.id.widget_item_emoji, row.emoji)
        rv.setTextViewText(R.id.widget_item_name, row.name)

        if (row.isNumerical) {
            rv.setViewVisibility(R.id.widget_item_progress, View.VISIBLE)
            rv.setTextViewText(R.id.widget_item_progress, "${row.progress}/${row.target}")
        } else {
            rv.setViewVisibility(R.id.widget_item_progress, View.GONE)
        }

        val isDone = row.progress >= row.target
        val isPartial = row.progress > 0 && !isDone
        val bgRes = when {
            isDone -> R.drawable.widget_circle_done
            isPartial -> R.drawable.widget_circle_partial
            else -> R.drawable.widget_circle_incomplete
        }
        rv.setInt(R.id.widget_item_check_container, "setBackgroundResource", bgRes)
        rv.setTextViewText(
            R.id.widget_item_check_text,
            when {
                isDone -> "✓"
                isPartial -> "${row.progress}"
                else -> ""
            }
        )

        val fillInIntent = Intent().apply {
            putExtra(HabitsWidgetReceiver.EXTRA_HABIT_ID, row.id)
        }
        rv.setOnClickFillInIntent(R.id.widget_item_root, fillInIntent)
        return rv
    }
}
"""

# ---------------------------------------------------------------------------
# 7. VIEWMODEL & STATE
# ---------------------------------------------------------------------------

FILES["app/src/main/java/com/myhabits/app/presentation/home/HomeViewModel.kt"] = """package com.myhabits.app.presentation.home

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.myhabits.app.data.repository.HabitRepository
import com.myhabits.app.domain.model.HabitDayItem
import com.myhabits.app.domain.model.HabitDomain
import com.myhabits.app.domain.model.SortMode
import com.myhabits.app.domain.streak.StreakCalculator
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.temporal.TemporalAdjusters

data class DayProgressSummary(
    val date: LocalDate,
    val completed: Int,
    val total: Int
) {
    val ratio: Float get() = if (total == 0) 0f else completed.toFloat() / total.toFloat()
}

data class HomeUiState(
    val selectedDate: LocalDate = LocalDate.now(),
    val weekStart: LocalDate = LocalDate.now().with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY)),
    val weekDays: List<DayProgressSummary> = emptyList(),
    val items: List<HabitDayItem> = emptyList(),
    val sortMode: SortMode = SortMode.INCOMPLETE_FIRST,
    val completedCount: Int = 0,
    val totalCount: Int = 0
)

class HomeViewModel(private val repository: HabitRepository) : ViewModel() {

    private val selectedDate = MutableStateFlow(LocalDate.now())
    private val weekStart = MutableStateFlow(
        LocalDate.now().with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))
    )

    val uiState: StateFlow<HomeUiState> = combine(
        repository.observeHabits(),
        repository.observeAllActivities(),
        repository.observeSortMode(),
        selectedDate,
        weekStart
    ) { habits, activitiesMap, sortMode, selDate, wStart ->
        val today = LocalDate.now()

        // Weekly calendar progress circles (Monday..Sunday)
        val weekSummaries = (0..6).map { offset ->
            val d = wStart.plusDays(offset.toLong())
            val scheduled = habits.filter { it.isScheduledOn(d) }
            val done = scheduled.count { h ->
                val p = activitiesMap[h.id]?.get(d) ?: 0
                p >= h.effectiveTarget()
            }
            DayProgressSummary(date = d, completed = done, total = scheduled.size)
        }

        // Scheduled habits for selected date
        val scheduledForSelected = habits.filter { it.isScheduledOn(selDate) }
        val dayItems = scheduledForSelected.map { habit ->
            val habitHistory = activitiesMap[habit.id] ?: emptyMap()
            val progress = habitHistory[selDate] ?: 0
            val target = habit.effectiveTarget()
            val stats = StreakCalculator.calculateStats(habit, habitHistory, today)
            val completedDates = habitHistory.filterValues { it >= target }.keys
            HabitDayItem(
                habit = habit,
                date = selDate,
                progress = progress,
                target = target,
                isCompleted = progress >= target,
                currentStreak = stats.currentStreak,
                weeklyCompletedDays = StreakCalculator.weeklyCompletedCount(completedDates, selDate)
            )
        }

        val sortedItems = when (sortMode) {
            SortMode.MANUAL -> dayItems.sortedBy { it.habit.sortOrder }
            SortMode.INCOMPLETE_FIRST -> dayItems.sortedWith(
                compareBy<HabitDayItem> { it.isCompleted }.thenBy { it.habit.sortOrder }
            )
        }

        HomeUiState(
            selectedDate = selDate,
            weekStart = wStart,
            weekDays = weekSummaries,
            items = sortedItems,
            sortMode = sortMode,
            completedCount = sortedItems.count { it.isCompleted },
            totalCount = sortedItems.size
        )
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), HomeUiState())

    fun selectDate(date: LocalDate) {
        selectedDate.value = date
        weekStart.value = date.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))
    }

    fun previousWeek() {
        weekStart.value = weekStart.value.minusWeeks(1)
    }

    fun nextWeek() {
        weekStart.value = weekStart.value.plusWeeks(1)
    }

    fun toggleSortMode() {
        viewModelScope.launch {
            val next = if (uiState.value.sortMode == SortMode.INCOMPLETE_FIRST) {
                SortMode.MANUAL
            } else {
                SortMode.INCOMPLETE_FIRST
            }
            repository.setSortMode(next)
        }
    }

    fun moveHabitUp(habitId: Long) {
        viewModelScope.launch {
            val currentOrder = uiState.value.items.map { it.habit.id }.toMutableList()
            val idx = currentOrder.indexOf(habitId)
            if (idx > 0) {
                val tmp = currentOrder[idx - 1]
                currentOrder[idx - 1] = currentOrder[idx]
                currentOrder[idx] = tmp
                repository.updateSortOrders(currentOrder)
            }
        }
    }

    fun moveHabitDown(habitId: Long) {
        viewModelScope.launch {
            val currentOrder = uiState.value.items.map { it.habit.id }.toMutableList()
            val idx = currentOrder.indexOf(habitId)
            if (idx in 0 until currentOrder.lastIndex) {
                val tmp = currentOrder[idx + 1]
                currentOrder[idx + 1] = currentOrder[idx]
                currentOrder[idx] = tmp
                repository.updateSortOrders(currentOrder)
            }
        }
    }

    fun tapCompletion(habitId: Long, date: LocalDate) {
        if (date.isAfter(LocalDate.now())) return
        viewModelScope.launch {
            repository.tapHabitCompletion(habitId, date)
        }
    }

    fun saveHabit(habit: HabitDomain) {
        viewModelScope.launch {
            repository.saveHabit(habit)
        }
    }

    fun deleteHabit(habit: HabitDomain) {
        viewModelScope.launch {
            repository.deleteHabit(habit)
        }
    }

    class Factory(private val repository: HabitRepository) : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T {
            return HomeViewModel(repository) as T
        }
    }
}
"""

# ---------------------------------------------------------------------------
# 8. COMPOSE UI SCREENS (HOME, DETAILS + HEATMAP, CREATE/EDIT FORM)
# ---------------------------------------------------------------------------

FILES["app/src/main/java/com/myhabits/app/presentation/home/HomeScreen.kt"] = """package com.myhabits.app.presentation.home

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowLeft
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowUp
import androidx.compose.material.icons.filled.SwapVert
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.myhabits.app.domain.model.HabitDayItem
import com.myhabits.app.domain.model.HabitType
import com.myhabits.app.domain.model.ScheduleType
import com.myhabits.app.domain.model.SortMode
import com.myhabits.app.ui.theme.HabitColors
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.time.format.TextStyle
import java.util.Locale

@Composable
fun HomeScreen(
    state: HomeUiState,
    onSelectDate: (LocalDate) -> Unit,
    onPrevWeek: () -> Unit,
    onNextWeek: () -> Unit,
    onToggleSort: () -> Unit,
    onTapHabitCircle: (Long, LocalDate) -> Unit,
    onOpenHabitDetail: (Long) -> Unit,
    onMoveUp: (Long) -> Unit,
    onMoveDown: (Long) -> Unit,
    onAddHabit: () -> Unit
) {
    val today = LocalDate.now()
    val isFutureDate = state.selectedDate.isAfter(today)
    val headerFormatter = DateTimeFormatter.ofPattern("EEEE, MMM d")

    Scaffold(
        containerColor = HabitColors.Background,
        floatingActionButton = {
            FloatingActionButton(
                onClick = onAddHabit,
                containerColor = HabitColors.Green,
                contentColor = Color.Black,
                shape = CircleShape
            ) {
                Icon(Icons.Default.Add, contentDescription = "Add habit")
            }
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(horizontal = 16.dp)
        ) {
            Spacer(Modifier.height(14.dp))

            // Header: Current date + Sort toggle
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = if (state.selectedDate == today) "Today" else state.selectedDate.format(DateTimeFormatter.ofPattern("MMM d")),
                        style = MaterialTheme.typography.headlineMedium
                    )
                    Text(
                        text = state.selectedDate.format(headerFormatter),
                        style = MaterialTheme.typography.bodyMedium
                    )
                }

                FilterChip(
                    selected = state.sortMode == SortMode.MANUAL,
                    onClick = onToggleSort,
                    label = {
                        Text(
                            if (state.sortMode == SortMode.INCOMPLETE_FIRST) "Auto" else "Manual",
                            fontSize = 12.sp
                        )
                    },
                    leadingIcon = {
                        Icon(Icons.Default.SwapVert, contentDescription = "Sort mode", Modifier.size(16.dp))
                    },
                    colors = FilterChipDefaults.filterChipColors(
                        containerColor = HabitColors.Card,
                        selectedContainerColor = HabitColors.CardElevated,
                        labelColor = HabitColors.TextSecondary,
                        selectedLabelColor = HabitColors.TextPrimary
                    ),
                    border = null
                )
            }

            Spacer(Modifier.height(16.dp))

            // Weekly calendar strip with prev/next week navigation
            Surface(
                color = HabitColors.Surface,
                shape = RoundedCornerShape(18.dp),
                modifier = Modifier.fillMaxWidth()
            ) {
                Column(modifier = Modifier.padding(vertical = 10.dp, horizontal = 8.dp)) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        IconButton(onClick = onPrevWeek, modifier = Modifier.size(32.dp)) {
                            Icon(Icons.AutoMirrored.Filled.KeyboardArrowLeft, "Previous week", tint = HabitColors.TextSecondary)
                        }
                        val weekLabel = "${state.weekStart.format(DateTimeFormatter.ofPattern("MMM d"))} – ${state.weekStart.plusDays(6).format(DateTimeFormatter.ofPattern("MMM d"))}"
                        Text(weekLabel, style = MaterialTheme.typography.labelMedium)
                        IconButton(onClick = onNextWeek, modifier = Modifier.size(32.dp)) {
                            Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, "Next week", tint = HabitColors.TextSecondary)
                        }
                    }

                    Spacer(Modifier.height(8.dp))

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceAround
                    ) {
                        state.weekDays.forEach { summary ->
                            val isSelected = summary.date == state.selectedDate
                            val isDayFuture = summary.date.isAfter(today)
                            Column(
                                horizontalAlignment = Alignment.CenterHorizontally,
                                modifier = Modifier
                                    .clip(RoundedCornerShape(12.dp))
                                    .background(if (isSelected) HabitColors.CardElevated else Color.Transparent)
                                    .clickable { onSelectDate(summary.date) }
                                    .padding(horizontal = 8.dp, vertical = 6.dp)
                            ) {
                                Text(
                                    text = summary.date.dayOfWeek.getDisplayName(TextStyle.SHORT, Locale.getDefault()).take(1),
                                    fontSize = 11.sp,
                                    color = if (isSelected) HabitColors.TextPrimary else HabitColors.TextMuted
                                )
                                Spacer(Modifier.height(4.dp))
                                Box(contentAlignment = Alignment.Center, modifier = Modifier.size(30.dp)) {
                                    Canvas(modifier = Modifier.fillMaxSize()) {
                                        drawCircle(
                                            color = HabitColors.HeatmapEmpty,
                                            style = Stroke(width = 3.dp.toPx())
                                        )
                                        if (summary.ratio > 0f && !isDayFuture) {
                                            drawArc(
                                                color = if (summary.ratio >= 1f) HabitColors.Green else HabitColors.Orange,
                                                startAngle = -90f,
                                                sweepAngle = 360f * summary.ratio,
                                                useCenter = false,
                                                style = Stroke(width = 3.dp.toPx(), cap = StrokeCap.Round)
                                            )
                                        }
                                    }
                                    Text(
                                        text = summary.date.dayOfMonth.toString(),
                                        fontSize = 12.sp,
                                        fontWeight = if (isSelected) FontWeight.Bold else FontWeight.Normal,
                                        color = if (isDayFuture) HabitColors.TextMuted else HabitColors.TextPrimary
                                    )
                                }
                            }
                        }
                    }
                }
            }

            Spacer(Modifier.height(14.dp))

            // Daily completion summary bar
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = if (isFutureDate) "Future preview (read-only)" else "${state.completedCount} of ${state.totalCount} completed",
                    style = MaterialTheme.typography.bodyMedium
                )
                if (state.totalCount > 0) {
                    val pct = (state.completedCount * 100) / state.totalCount
                    Text(
                        text = "$pct%",
                        color = if (pct == 100) HabitColors.Green else HabitColors.Orange,
                        fontWeight = FontWeight.SemiBold,
                        fontSize = 13.sp
                    )
                }
            }

            Spacer(Modifier.height(10.dp))

            if (state.items.isEmpty()) {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Text("No habits scheduled for this day.", color = HabitColors.TextSecondary)
                }
            } else {
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(10.dp),
                    contentPadding = PaddingValues(bottom = 96.dp)
                ) {
                    itemsIndexed(state.items, key = { _, item -> item.habit.id }) { index, item ->
                        HabitCard(
                            item = item,
                            isReadOnly = isFutureDate,
                            showReorderControls = state.sortMode == SortMode.MANUAL,
                            canMoveUp = index > 0,
                            canMoveDown = index < state.items.lastIndex,
                            onTapInfo = { onOpenHabitDetail(item.habit.id) },
                            onTapCircle = { onTapHabitCircle(item.habit.id, state.selectedDate) },
                            onMoveUp = { onMoveUp(item.habit.id) },
                            onMoveDown = { onMoveDown(item.habit.id) }
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun HabitCard(
    item: HabitDayItem,
    isReadOnly: Boolean,
    showReorderControls: Boolean,
    canMoveUp: Boolean,
    canMoveDown: Boolean,
    onTapInfo: () -> Unit,
    onTapCircle: () -> Unit,
    onMoveUp: () -> Unit,
    onMoveDown: () -> Unit
) {
    val scale by animateFloatAsState(if (item.isCompleted) 1.0f else 0.96f, label = "circleScale")
    val ringColor by animateColorAsState(
        when {
            item.isCompleted -> HabitColors.Green
            item.progress > 0 -> HabitColors.Orange
            else -> HabitColors.Divider
        },
        label = "ringColor"
    )

    Surface(
        color = HabitColors.Card,
        shape = RoundedCornerShape(18.dp),
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .clickable(onClick = onTapInfo)
                .padding(horizontal = 16.dp, vertical = 14.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(text = item.habit.emoji, fontSize = 24.sp)
            Spacer(Modifier.width(14.dp))

            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = item.habit.name,
                    style = MaterialTheme.typography.titleMedium,
                    color = if (item.isCompleted) HabitColors.TextSecondary else HabitColors.TextPrimary
                )
                Spacer(Modifier.height(2.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    val streakUnit = if (item.habit.scheduleType == ScheduleType.WEEKLY_TARGET) "w" else "d"
                    Text(
                        text = "🔥 ${item.currentStreak}$streakUnit",
                        fontSize = 12.sp,
                        color = if (item.currentStreak > 0) HabitColors.Orange else HabitColors.TextMuted
                    )
                    if (item.habit.type == HabitType.NUMERICAL) {
                        Text(
                            text = "${item.progress}/${item.target}",
                            fontSize = 12.sp,
                            color = if (item.isCompleted) HabitColors.Green else HabitColors.Orange
                        )
                    }
                    if (item.habit.scheduleType == ScheduleType.WEEKLY_TARGET) {
                        Text(
                            text = "${item.weeklyCompletedDays}/${item.habit.weeklyTarget} this wk",
                            fontSize = 12.sp,
                            color = HabitColors.TextSecondary
                        )
                    }
                }
            }

            if (showReorderControls) {
                IconButton(onClick = onMoveUp, enabled = canMoveUp, modifier = Modifier.size(30.dp)) {
                    Icon(
                        Icons.Default.KeyboardArrowUp,
                        contentDescription = "Move up",
                        tint = if (canMoveUp) HabitColors.TextSecondary else HabitColors.Divider
                    )
                }
                IconButton(onClick = onMoveDown, enabled = canMoveDown, modifier = Modifier.size(30.dp)) {
                    Icon(
                        Icons.Default.KeyboardArrowDown,
                        contentDescription = "Move down",
                        tint = if (canMoveDown) HabitColors.TextSecondary else HabitColors.Divider
                    )
                }
                Spacer(Modifier.width(4.dp))
            }

            // Completion circle (tap to complete / increment by 1)
            Box(
                contentAlignment = Alignment.Center,
                modifier = Modifier
                    .size(40.dp)
                    .scale(scale)
                    .clip(CircleShape)
                    .background(if (item.isCompleted) HabitColors.Green else Color.Transparent)
                    .clickable(enabled = !isReadOnly, onClick = onTapCircle)
            ) {
                if (item.isCompleted) {
                    Icon(Icons.Default.Check, contentDescription = "Completed", tint = Color.Black, modifier = Modifier.size(22.dp))
                } else {
                    Canvas(modifier = Modifier.fillMaxSize()) {
                        drawCircle(color = HabitColors.Divider, style = Stroke(width = 2.5.dp.toPx()))
                        if (item.progress > 0 && item.target > 0) {
                            drawArc(
                                color = ringColor,
                                startAngle = -90f,
                                sweepAngle = 360f * (item.progress.toFloat() / item.target.toFloat()),
                                useCenter = false,
                                style = Stroke(width = 2.5.dp.toPx(), cap = StrokeCap.Round)
                            )
                        }
                    }
                    if (item.habit.type == HabitType.NUMERICAL && item.progress > 0) {
                        Text(
                            text = item.progress.toString(),
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold,
                            color = HabitColors.Orange
                        )
                    }
                }
            }
        }
    }
}
"""

FILES["app/src/main/java/com/myhabits/app/presentation/habitdetail/HabitDetailScreen.kt"] = """package com.myhabits.app.presentation.habitdetail

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material.icons.filled.Remove
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.myhabits.app.domain.model.HabitDomain
import com.myhabits.app.domain.model.HabitType
import com.myhabits.app.domain.model.ScheduleType
import com.myhabits.app.domain.model.StatsPeriod
import com.myhabits.app.domain.streak.StreakCalculator
import com.myhabits.app.ui.theme.HabitColors
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.temporal.TemporalAdjusters

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HabitDetailScreen(
    habit: HabitDomain,
    activities: Map<LocalDate, Int>,
    onBack: () -> Unit,
    onEdit: () -> Unit,
    onDelete: () -> Unit,
    onIncrementToday: () -> Unit,
    onDecrementToday: () -> Unit
) {
    var selectedPeriod by remember { mutableStateOf(StatsPeriod.ALL_TIME) }
    var showDeleteDialog by remember { mutableStateOf(false) }

    val today = LocalDate.now()
    val todayProgress = activities[today] ?: 0
    val target = habit.effectiveTarget()
    val stats = remember(habit, activities, selectedPeriod) {
        StreakCalculator.calculateStats(habit, activities, today, selectedPeriod)
    }
    val streakUnit = if (habit.scheduleType == ScheduleType.WEEKLY_TARGET) "w" else "d"

    if (showDeleteDialog) {
        AlertDialog(
            onDismissRequest = { showDeleteDialog = false },
            containerColor = HabitColors.Card,
            title = { Text("Delete Habit?", color = HabitColors.TextPrimary) },
            text = {
                Text(
                    "Deleting \"${habit.name}\" permanently removes all its recorded history.",
                    color = HabitColors.TextSecondary
                )
            },
            confirmButton = {
                TextButton(onClick = { showDeleteDialog = false; onDelete() }) {
                    Text("Delete", color = HabitColors.Red)
                }
            },
            dismissButton = {
                TextButton(onClick = { showDeleteDialog = false }) {
                    Text("Cancel", color = HabitColors.TextSecondary)
                }
            }
        )
    }

    Scaffold(
        containerColor = HabitColors.Background,
        topBar = {
            TopAppBar(
                colors = TopAppBarDefaults.topAppBarColors(containerColor = HabitColors.Background),
                title = {},
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, "Back", tint = HabitColors.TextPrimary)
                    }
                },
                actions = {
                    IconButton(onClick = onEdit) {
                        Icon(Icons.Default.Edit, "Edit", tint = HabitColors.TextPrimary)
                    }
                    IconButton(onClick = { showDeleteDialog = true }) {
                        Icon(Icons.Default.Delete, "Delete", tint = HabitColors.Red)
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 16.dp)
        ) {
            // Emoji + name + streak
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(habit.emoji, fontSize = 36.sp)
                Spacer(Modifier.width(12.dp))
                Column {
                    Text(habit.name, style = MaterialTheme.typography.headlineMedium)
                    Text(
                        "🔥 Current streak: ${stats.currentStreak}$streakUnit",
                        color = if (stats.currentStreak > 0) HabitColors.Orange else HabitColors.TextSecondary,
                        fontSize = 14.sp
                    )
                }
            }

            Spacer(Modifier.height(20.dp))

            // Completion action card (with visible minus button for numerical habits)
            Surface(
                color = HabitColors.Card,
                shape = RoundedCornerShape(18.dp),
                modifier = Modifier.fillMaxWidth()
            ) {
                Row(
                    modifier = Modifier.padding(16.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Column {
                        Text("Today's progress", style = MaterialTheme.typography.labelMedium)
                        Text(
                            text = if (habit.type == HabitType.NUMERICAL) "$todayProgress / $target"
                            else if (todayProgress >= 1) "Completed" else "Incomplete",
                            color = if (todayProgress >= target) HabitColors.Green else HabitColors.TextPrimary,
                            fontSize = 18.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }

                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        if (habit.type == HabitType.NUMERICAL) {
                            FilledTonalIconButton(
                                onClick = onDecrementToday,
                                enabled = todayProgress > 0,
                                colors = IconButtonDefaults.filledTonalIconButtonColors(
                                    containerColor = HabitColors.CardElevated
                                )
                            ) {
                                Icon(Icons.Default.Remove, "Decrease progress", tint = HabitColors.TextPrimary)
                            }
                            FilledIconButton(
                                onClick = onIncrementToday,
                                enabled = todayProgress < target,
                                colors = IconButtonDefaults.filledIconButtonColors(
                                    containerColor = HabitColors.Green
                                )
                            ) {
                                Icon(Icons.Default.Add, "Increase progress", tint = Color.Black)
                            }
                        } else {
                            Button(
                                onClick = onIncrementToday,
                                colors = ButtonDefaults.buttonColors(
                                    containerColor = if (todayProgress >= 1) HabitColors.CardElevated else HabitColors.Green,
                                    contentColor = if (todayProgress >= 1) HabitColors.TextPrimary else Color.Black
                                )
                            ) {
                                Text(if (todayProgress >= 1) "Undo" else "Complete")
                            }
                        }
                    }
                }
            }

            Spacer(Modifier.height(18.dp))

            // Statistics period selector
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                listOf(
                    StatsPeriod.THIS_WEEK to "This week",
                    StatsPeriod.THIS_MONTH to "This month",
                    StatsPeriod.ALL_TIME to "All time"
                ).forEach { (period, label) ->
                    FilterChip(
                        selected = selectedPeriod == period,
                        onClick = { selectedPeriod = period },
                        label = { Text(label, fontSize = 12.sp) },
                        colors = FilterChipDefaults.filterChipColors(
                            containerColor = HabitColors.Card,
                            selectedContainerColor = HabitColors.Green,
                            selectedLabelColor = Color.Black
                        ),
                        border = null
                    )
                }
            }

            Spacer(Modifier.height(12.dp))

            // Stats grid
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                StatCard("Completion", "${(stats.completionRate * 100).toInt()}%", HabitColors.Green, Modifier.weight(1f))
                StatCard("Total", "${stats.totalCompletions}", HabitColors.TextPrimary, Modifier.weight(1f))
                StatCard("Best Streak", "${stats.bestStreak}$streakUnit", HabitColors.Orange, Modifier.weight(1f))
            }

            Spacer(Modifier.height(20.dp))

            // Activity Heatmap (last 12 weeks)
            Text("Activity Heatmap", style = MaterialTheme.typography.titleMedium)
            Spacer(Modifier.height(10.dp))
            ActivityHeatmap(activities = activities, target = target, today = today)

            Spacer(Modifier.height(32.dp))
        }
    }
}

@Composable
private fun StatCard(label: String, value: String, valueColor: Color, modifier: Modifier = Modifier) {
    Surface(
        color = HabitColors.Card,
        shape = RoundedCornerShape(16.dp),
        modifier = modifier
    ) {
        Column(modifier = Modifier.padding(14.dp)) {
            Text(label, style = MaterialTheme.typography.labelMedium)
            Spacer(Modifier.height(4.dp))
            Text(value, color = valueColor, fontSize = 20.sp, fontWeight = FontWeight.Bold)
        }
    }
}

@Composable
private fun ActivityHeatmap(
    activities: Map<LocalDate, Int>,
    target: Int,
    today: LocalDate
) {
    val weeksToShow = 14
    val endWeekMonday = today.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))
    val startMonday = endWeekMonday.minusWeeks((weeksToShow - 1).toLong())

    Surface(
        color = HabitColors.Card,
        shape = RoundedCornerShape(18.dp),
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(14.dp),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            for (w in 0 until weeksToShow) {
                Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
                    for (d in 0..6) {
                        val date = startMonday.plusWeeks(w.toLong()).plusDays(d.toLong())
                        val progress = activities[date] ?: 0
                        val color = when {
                            date.isAfter(today) -> Color.Transparent
                            progress >= target -> HabitColors.Green
                            progress > 0 && progress >= target / 2f -> HabitColors.GreenMid
                            progress > 0 -> HabitColors.GreenDim
                            else -> HabitColors.HeatmapEmpty
                        }
                        Box(
                            modifier = Modifier
                                .size(16.dp)
                                .clip(RoundedCornerShape(4.dp))
                                .background(color)
                        )
                    }
                }
            }
        }
    }
}
"""

FILES["app/src/main/java/com/myhabits/app/presentation/habitform/HabitFormScreen.kt"] = """package com.myhabits.app.presentation.habitform

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import com.myhabits.app.domain.model.HabitDomain
import com.myhabits.app.domain.model.HabitType
import com.myhabits.app.domain.model.ScheduleType
import com.myhabits.app.ui.theme.HabitColors
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.format.TextStyle
import java.util.Locale

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HabitFormScreen(
    existing: HabitDomain?,
    onBack: () -> Unit,
    onSave: (HabitDomain) -> Unit
) {
    var name by remember { mutableStateOf(existing?.name ?: "") }
    var emoji by remember { mutableStateOf(existing?.emoji ?: "✅") }
    var type by remember { mutableStateOf(existing?.type ?: HabitType.CHECKBOX) }
    var targetText by remember { mutableStateOf((existing?.numericalTarget ?: 10).toString()) }
    var scheduleType by remember { mutableStateOf(existing?.scheduleType ?: ScheduleType.DAILY) }
    var selectedDays by remember { mutableStateOf(existing?.selectedWeekdays ?: emptySet()) }
    var weeklyTargetText by remember { mutableStateOf((existing?.weeklyTarget ?: 3).toString()) }
    var errorMessage by remember { mutableStateOf<String?>(null) }

    Scaffold(
        containerColor = HabitColors.Background,
        topBar = {
            TopAppBar(
                colors = TopAppBarDefaults.topAppBarColors(containerColor = HabitColors.Background),
                title = { Text(if (existing == null) "New Habit" else "Edit Habit", color = HabitColors.TextPrimary) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, "Back", tint = HabitColors.TextPrimary)
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                OutlinedTextField(
                    value = emoji,
                    onValueChange = { emoji = it.take(4) },
                    label = { Text("Emoji") },
                    singleLine = true,
                    modifier = Modifier.width(90.dp)
                )
                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it; errorMessage = null },
                    label = { Text("Habit name") },
                    singleLine = true,
                    modifier = Modifier.weight(1f)
                )
            }

            // Habit type
            Text("Habit Type", style = MaterialTheme.typography.titleMedium)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                FilterChip(
                    selected = type == HabitType.CHECKBOX,
                    onClick = { type = HabitType.CHECKBOX },
                    label = { Text("Checkbox") }
                )
                FilterChip(
                    selected = type == HabitType.NUMERICAL,
                    onClick = { type = HabitType.NUMERICAL },
                    label = { Text("Numerical") }
                )
            }

            if (type == HabitType.NUMERICAL) {
                OutlinedTextField(
                    value = targetText,
                    onValueChange = { targetText = it.filter(Char::isDigit) },
                    label = { Text("Daily target (positive integer)") },
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )
            }

            // Schedule type
            Text("Schedule", style = MaterialTheme.typography.titleMedium)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                FilterChip(
                    selected = scheduleType == ScheduleType.DAILY,
                    onClick = { scheduleType = ScheduleType.DAILY },
                    label = { Text("Daily") }
                )
                FilterChip(
                    selected = scheduleType == ScheduleType.SELECTED_WEEKDAYS,
                    onClick = { scheduleType = ScheduleType.SELECTED_WEEKDAYS },
                    label = { Text("Weekdays") }
                )
                FilterChip(
                    selected = scheduleType == ScheduleType.WEEKLY_TARGET,
                    onClick = { scheduleType = ScheduleType.WEEKLY_TARGET },
                    label = { Text("Weekly goal") }
                )
            }

            if (scheduleType == ScheduleType.SELECTED_WEEKDAYS) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    DayOfWeek.entries.forEach { day ->
                        val isSelected = selectedDays.contains(day)
                        FilterChip(
                            selected = isSelected,
                            onClick = {
                                selectedDays = if (isSelected) selectedDays - day else selectedDays + day
                            },
                            label = {
                                Text(day.getDisplayName(TextStyle.SHORT, Locale.getDefault()).take(1))
                            }
                        )
                    }
                }
            }

            if (scheduleType == ScheduleType.WEEKLY_TARGET) {
                OutlinedTextField(
                    value = weeklyTargetText,
                    onValueChange = { weeklyTargetText = it.filter(Char::isDigit) },
                    label = { Text("Days per week (1–7)") },
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )
            }

            errorMessage?.let {
                Text(it, color = HabitColors.Red, style = MaterialTheme.typography.bodyMedium)
            }

            Spacer(Modifier.height(8.dp))

            Button(
                onClick = {
                    val trimmedName = name.trim()
                    val numTarget = targetText.toIntOrNull() ?: 0
                    val wkTarget = weeklyTargetText.toIntOrNull() ?: 0
                    when {
                        trimmedName.isEmpty() -> errorMessage = "Habit name cannot be empty."
                        type == HabitType.NUMERICAL && numTarget <= 0 -> errorMessage = "Numerical target must be greater than zero."
                        scheduleType == ScheduleType.SELECTED_WEEKDAYS && selectedDays.isEmpty() -> errorMessage = "Select at least one weekday."
                        scheduleType == ScheduleType.WEEKLY_TARGET && wkTarget !in 1..7 -> errorMessage = "Weekly target must be between 1 and 7."
                        else -> {
                            onSave(
                                HabitDomain(
                                    id = existing?.id ?: 0L,
                                    name = trimmedName,
                                    emoji = emoji.ifBlank { "✅" },
                                    type = type,
                                    numericalTarget = if (type == HabitType.NUMERICAL) numTarget else 1,
                                    scheduleType = scheduleType,
                                    selectedWeekdays = if (scheduleType == ScheduleType.SELECTED_WEEKDAYS) selectedDays else emptySet(),
                                    weeklyTarget = if (scheduleType == ScheduleType.WEEKLY_TARGET) wkTarget else 1,
                                    createdDate = existing?.createdDate ?: LocalDate.now(),
                                    sortOrder = existing?.sortOrder ?: 0
                                )
                            )
                        }
                    }
                },
                colors = ButtonDefaults.buttonColors(
                    containerColor = HabitColors.Green,
                    contentColor = Color.Black
                ),
                shape = RoundedCornerShape(14.dp),
                modifier = Modifier
                    .fillMaxWidth()
                    .height(52.dp)
            ) {
                Text("Save Habit")
            }
        }
    }
}
"""

# ---------------------------------------------------------------------------
# 9. MAIN ACTIVITY & NAVIGATION
# ---------------------------------------------------------------------------

FILES["app/src/main/java/com/myhabits/app/MainActivity.kt"] = """package com.myhabits.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.myhabits.app.presentation.habitdetail.HabitDetailScreen
import com.myhabits.app.presentation.habitform.HabitFormScreen
import com.myhabits.app.presentation.home.HomeScreen
import com.myhabits.app.presentation.home.HomeViewModel
import com.myhabits.app.ui.theme.MyHabitsTheme
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import java.time.LocalDate

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val app = application as MyHabitsApp

        setContent {
            MyHabitsTheme {
                val navController = rememberNavController()
                val homeVm: HomeViewModel = viewModel(factory = HomeViewModel.Factory(app.repository))
                val homeState by homeVm.uiState.collectAsStateWithLifecycle()

                NavHost(navController = navController, startDestination = "home") {
                    composable("home") {
                        HomeScreen(
                            state = homeState,
                            onSelectDate = homeVm::selectDate,
                            onPrevWeek = homeVm::previousWeek,
                            onNextWeek = homeVm::nextWeek,
                            onToggleSort = homeVm::toggleSortMode,
                            onTapHabitCircle = homeVm::tapCompletion,
                            onOpenHabitDetail = { id -> navController.navigate("detail/$id") },
                            onMoveUp = homeVm::moveHabitUp,
                            onMoveDown = homeVm::moveHabitDown,
                            onAddHabit = { navController.navigate("form/0") }
                        )
                    }

                    composable(
                        route = "detail/{habitId}",
                        arguments = listOf(navArgument("habitId") { type = NavType.LongType })
                    ) { entry ->
                        val habitId = entry.arguments?.getLong("habitId") ?: 0L
                        val habit by app.repository.observeHabit(habitId).collectAsState(initial = null)
                        val activities by app.repository.observeActivitiesForHabit(habitId).collectAsState(initial = emptyMap())
                        val h = habit
                        if (h != null) {
                            HabitDetailScreen(
                                habit = h,
                                activities = activities,
                                onBack = { navController.popBackStack() },
                                onEdit = { navController.navigate("form/${h.id}") },
                                onDelete = {
                                    homeVm.deleteHabit(h)
                                    navController.popBackStack("home", inclusive = false)
                                },
                                onIncrementToday = { homeVm.tapCompletion(h.id, LocalDate.now()) },
                                onDecrementToday = {
                                    CoroutineScope(Dispatchers.IO).launch {
                                        app.repository.decrementHabitProgress(h.id, LocalDate.now())
                                    }
                                }
                            )
                        }
                    }

                    composable(
                        route = "form/{habitId}",
                        arguments = listOf(navArgument("habitId") { type = NavType.LongType })
                    ) { entry ->
                        val habitId = entry.arguments?.getLong("habitId") ?: 0L
                        val existing by if (habitId > 0L) {
                            app.repository.observeHabit(habitId).collectAsState(initial = null)
                        } else {
                            androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf(null) }
                        }
                        HabitFormScreen(
                            existing = existing,
                            onBack = { navController.popBackStack() },
                            onSave = { saved ->
                                homeVm.saveHabit(saved)
                                navController.popBackStack()
                            }
                        )
                    }
                }
            }
        }
    }
}
"""

# ---------------------------------------------------------------------------
# 10. UNIT TESTS
# ---------------------------------------------------------------------------

FILES["app/src/test/java/com/myhabits/app/StreakCalculatorTest.kt"] = """package com.myhabits.app

import com.myhabits.app.domain.model.HabitDomain
import com.myhabits.app.domain.model.HabitType
import com.myhabits.app.domain.model.ScheduleType
import com.myhabits.app.domain.streak.StreakCalculator
import org.junit.Assert.assertEquals
import org.junit.Test
import java.time.DayOfWeek
import java.time.LocalDate

class StreakCalculatorTest {

    @Test
    fun dailyStreakCalculatesStrictly() {
        val today = LocalDate.of(2026, 5, 10)
        val habit = HabitDomain(
            id = 1, name = "Reading", emoji = "📖",
            type = HabitType.CHECKBOX, scheduleType = ScheduleType.DAILY,
            createdDate = today.minusDays(5)
        )
        val activities = mapOf(
            today.minusDays(2) to 1,
            today.minusDays(1) to 1,
            today to 1
        )
        val stats = StreakCalculator.calculateStats(habit, activities, today)
        assertEquals(3, stats.currentStreak)
        assertEquals(3, stats.bestStreak)
        assertEquals(3, stats.totalCompletions)
    }

    @Test
    fun selectedWeekdaysIgnoreUnscheduledDays() {
        // Monday May 11, Wednesday May 13, Friday May 15
        val fri = LocalDate.of(2026, 5, 15)
        val habit = HabitDomain(
            id = 2, name = "Run", emoji = "🏃",
            type = HabitType.CHECKBOX,
            scheduleType = ScheduleType.SELECTED_WEEKDAYS,
            selectedWeekdays = setOf(DayOfWeek.MONDAY, DayOfWeek.WEDNESDAY, DayOfWeek.FRIDAY),
            createdDate = LocalDate.of(2026, 5, 11)
        )
        val activities = mapOf(
            LocalDate.of(2026, 5, 11) to 1,
            LocalDate.of(2026, 5, 13) to 1,
            LocalDate.of(2026, 5, 15) to 1
        )
        val stats = StreakCalculator.calculateStats(habit, activities, fri)
        assertEquals(3, stats.currentStreak)
        assertEquals(1f, stats.completionRate, 0.001f)
    }

    @Test
    fun numericalHabitRequiresFullTarget() {
        val today = LocalDate.of(2026, 5, 10)
        val habit = HabitDomain(
            id = 3, name = "Discomfort", emoji = "🔥",
            type = HabitType.NUMERICAL, numericalTarget = 10,
            scheduleType = ScheduleType.DAILY, createdDate = today.minusDays(1)
        )
        val activities = mapOf(
            today.minusDays(1) to 10, // completed
            today to 7                // partial — must NOT count as completed
        )
        val stats = StreakCalculator.calculateStats(habit, activities, today)
        assertEquals(1, stats.currentStreak)
        assertEquals(1, stats.totalCompletions)
    }

    @Test
    fun weeklyTargetDoesNotPenalizeUnfinishedCurrentWeek() {
        // Today is Wednesday of the second week
        val wedWeek2 = LocalDate.of(2026, 5, 13)
        val habit = HabitDomain(
            id = 4, name = "Gym", emoji = "🏋️",
            type = HabitType.CHECKBOX,
            scheduleType = ScheduleType.WEEKLY_TARGET,
            weeklyTarget = 3,
            createdDate = LocalDate.of(2026, 5, 4)
        )
        val activities = mapOf(
            LocalDate.of(2026, 5, 4) to 1,
            LocalDate.of(2026, 5, 6) to 1,
            LocalDate.of(2026, 5, 8) to 1
        )
        val stats = StreakCalculator.calculateStats(habit, activities, wedWeek2)
        assertEquals(1, stats.currentStreak)
        assertEquals(1, stats.bestStreak)
    }
}
"""

# ---------------------------------------------------------------------------
# 11. GITHUB ACTIONS WORKFLOW
# ---------------------------------------------------------------------------

FILES[".github/workflows/android.yml"] = """name: Build My Habits APK

on:
  push:
    branches: [ "main", "master" ]
  pull_request:
    branches: [ "main", "master" ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up JDK 17
        uses: actions/setup-java@v4
        with:
          distribution: 'temurin'
          java-version: '17'

      - name: Set up Android SDK
        uses: android-actions/setup-android@v3

      - name: Set up Gradle
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.7'

      - name: Run Unit Tests
        run: gradle testDebugUnitTest --stacktrace

      - name: Build Debug APK
        run: gradle assembleDebug --stacktrace

      - name: Upload Debug APK
        uses: actions/upload-artifact@v4
        with:
          name: My-Habits-Debug
          path: app/build/outputs/apk/debug/*.apk
          if-no-files-found: error

      - name: Decode Release Keystore (if configured)
        if: env.KEYSTORE_BASE64 != ''
        env:
          KEYSTORE_BASE64: ${{ secrets.KEYSTORE_BASE64 }}
        run: |
          echo "$KEYSTORE_BASE64" | base64 -d > app/release.keystore

      - name: Build Signed Release APK
        if: env.KEYSTORE_BASE64 != '' && env.KEYSTORE_PASSWORD != '' && env.KEY_ALIAS != '' && env.KEY_PASSWORD != ''
        env:
          KEYSTORE_FILE: release.keystore
          KEYSTORE_BASE64: ${{ secrets.KEYSTORE_BASE64 }}
          KEYSTORE_PASSWORD: ${{ secrets.KEYSTORE_PASSWORD }}
          KEY_ALIAS: ${{ secrets.KEY_ALIAS }}
          KEY_PASSWORD: ${{ secrets.KEY_PASSWORD }}
        run: gradle assembleRelease --stacktrace

      - name: Upload Signed Release APK
        if: env.KEYSTORE_BASE64 != '' && env.KEYSTORE_PASSWORD != '' && env.KEY_ALIAS != '' && env.KEY_PASSWORD != ''
        env:
          KEYSTORE_BASE64: ${{ secrets.KEYSTORE_BASE64 }}
          KEYSTORE_PASSWORD: ${{ secrets.KEYSTORE_PASSWORD }}
          KEY_ALIAS: ${{ secrets.KEY_ALIAS }}
          KEY_PASSWORD: ${{ secrets.KEY_PASSWORD }}
        uses: actions/upload-artifact@v4
        with:
          name: My-Habits-Release
          path: app/build/outputs/apk/release/*.apk
          if-no-files-found: warn
"""

# ---------------------------------------------------------------------------
# 12. README.MD (BEGINNER-FRIENDLY DOCUMENTATION)
# ---------------------------------------------------------------------------

FILES["README.md"] = """# My Habits

A minimalist, completely **offline** Android habit tracker built with **Kotlin**, **Jetpack Compose**, **Material 3**, **Room Database**, and a native **Android Home Screen Widget**.

## Features
- **Zero internet permission** — 100% local Room persistence.
- **Checkbox & Numerical habits** (with tap-to-increment and minus button inside details).
- **3 Scheduling modes:** Daily, Selected Weekdays, Weekly Target (1–7 days/week).
- **Strict streak tracking** calculated directly from activity history (no freezes).
- **Activity heatmap** + completion percentage (`This week`, `This month`, `All time`).
- **Auto (incomplete-first) & Manual ordering** persisted locally.
- **Resizable Home Screen Widget** synchronized with Room Database.
- **GitHub Actions CI/CD** producing `My-Habits-Debug` and optional signed `My-Habits-Release` APKs.

## How to Open in Android Studio
1. Open Android Studio.
2. Select **Open** and choose the `MyHabits` folder.
3. Wait for Gradle Sync to finish.
4. Click **Run** to install on an emulator or Android 8.0+ (API 26+) device.

## How to Push to GitHub & Download the APK
```bash
cd MyHabits
git init
git add .
git commit -m "Initial commit: My Habits offline Android app"
git branch -M main
git remote add origin https://github.com/<YOUR_USERNAME>/<YOUR_REPO>.git
git push -u origin main