using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

/// <summary>
/// CogniMind Module 120 — DataExporter
/// Serialises session statistics to a persistent JSON file at the end of each game.
/// Appends to an existing JSON array so all previous sessions are preserved.
/// The JSON key names match exactly what preprocess.py expects.
/// </summary>
public class DataExporter : MonoBehaviour
{
    // ── Singleton ──────────────────────────────────────────────────────────────
    public static DataExporter Instance { get; private set; }

    /// <summary>Absolute path where the last session file was written.</summary>
    public string lastExportPath { get; private set; }

    // ── Unity Lifecycle ────────────────────────────────────────────────────────
    private void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }
        Instance = this;
        DontDestroyOnLoad(gameObject);
    }

    // ── Public API ─────────────────────────────────────────────────────────────

    /// <summary>
    /// Builds a session record from GameManager stats, serialises it to JSON,
    /// and appends it to the persistent game_sessions.json file.
    /// Called automatically by GameManager.EndGame().
    /// </summary>
    public void ExportSession()
    {
        GameManager gm = GameManager.Instance;
        if (gm == null)
        {
            Debug.LogError("[DataExporter] GameManager instance not found. Cannot export session.");
            return;
        }

        // ── Compute accuracy, guard against divide-by-zero ─────────────────────
        int   totalAnswers = gm.correctAnswers + gm.wrongAnswers;
        float accuracyPct  = totalAnswers > 0
            ? (float)gm.correctAnswers / totalAnswers * 100f
            : 0f;

        // ── Build session record ───────────────────────────────────────────────
        SessionRecord record = new SessionRecord
        {
            score            = gm.score,
            coins            = gm.coinsCollected,
            bomb_hits        = gm.bombHits,
            correct_answers  = gm.correctAnswers,
            wrong_answers    = gm.wrongAnswers,
            impulse_events   = gm.impulseEvents,
            session_duration = (float)Math.Round(gm.sessionDuration, 2),
            accuracy_pct     = (float)Math.Round(accuracyPct, 2),
            timestamp        = DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss")
        };

        // ── Determine file path ────────────────────────────────────────────────
        string filePath = Path.Combine(Application.persistentDataPath, "game_sessions.json");
        lastExportPath  = filePath;

        // ── Load existing sessions or start a new list ─────────────────────────
        SessionList sessionList = new SessionList();

        if (File.Exists(filePath))
        {
            try
            {
                string existingJson = File.ReadAllText(filePath);
                sessionList = JsonUtility.FromJson<SessionList>(existingJson);

                if (sessionList == null || sessionList.sessions == null)
                    sessionList = new SessionList();
            }
            catch (Exception ex)
            {
                Debug.LogWarning($"[DataExporter] Could not parse existing file — starting fresh. Error: {ex.Message}");
                sessionList = new SessionList();
            }
        }

        // ── Append new session and write back ──────────────────────────────────
        sessionList.sessions.Add(record);
        string json = JsonUtility.ToJson(sessionList, prettyPrint: true);

        try
        {
            File.WriteAllText(filePath, json);
            Debug.Log($"[DataExporter] Session exported successfully.\nPath: {filePath}");
            Debug.Log($"[DataExporter] Session data:\n{JsonUtility.ToJson(record, prettyPrint: true)}");

            // Auto-copy to project data folder
            string projectDataPath = System.IO.Path.Combine(
                Application.dataPath, 
                "..", "..", "data", "game_sessions.json");
            projectDataPath = System.IO.Path.GetFullPath(
                projectDataPath);
            
            try
            {
                System.IO.Directory.CreateDirectory(
                    System.IO.Path.GetDirectoryName(projectDataPath));
                System.IO.File.Copy(lastExportPath, 
                    projectDataPath, overwrite: true);
                Debug.Log("[DataExporter] Auto-copied to: " + 
                    projectDataPath);
            }
            catch (System.Exception e)
            {
                Debug.LogWarning("[DataExporter] Auto-copy failed: " 
                    + e.Message + 
                    "\nManually copy from: " + lastExportPath);
            }
        }
        catch (Exception ex)
        {
            Debug.LogError($"[DataExporter] Failed to write session file: {ex.Message}");
        }
    }

    // ── Serialisable Data Structures ───────────────────────────────────────────

    /// <summary>
    /// Wrapper list required because JsonUtility cannot serialise a raw List at root level.
    /// </summary>
    [Serializable]
    private class SessionList
    {
        public List<SessionRecord> sessions = new List<SessionRecord>();
    }

    /// <summary>
    /// One game session record. Field names match the keys expected by preprocess.py.
    /// </summary>
    [Serializable]
    private class SessionRecord
    {
        public int    score;
        public int    coins;
        public int    bomb_hits;
        public int    correct_answers;
        public int    wrong_answers;
        public int    impulse_events;
        public float  session_duration;
        public float  accuracy_pct;
        public string timestamp;
    }
}
