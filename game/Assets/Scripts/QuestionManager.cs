using UnityEngine;
using System.Collections;
using System.Collections.Generic;

public class QuestionManager : MonoBehaviour
{
    public static QuestionManager Instance { get; private set; }

    private class Question {
        public string text;
        public string[] options;
        public int correctIndex;

        public Question(string text, string[] options, int correctIndex)
        {
            this.text = text;
            this.options = options;
            this.correctIndex = correctIndex;
        }
    }

    private List<Question> questions;
    private Question currentQuestion;
    private float questionStartTime;
    private bool questionActive = false;

    private string feedbackText = "";
    private Color feedbackColor = Color.white;
    private float feedbackTimer = 0f;

    void Awake() {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }
        Instance = this;
        DontDestroyOnLoad(gameObject);
    }

    void Update()
    {
        if (feedbackTimer > 0f)
            feedbackTimer -= Time.deltaTime;
    }

    void Start() {
        questions = new List<Question>
        {
            new Question(
                "What is 9 x 7?",
                new string[] {"54","63","72","81"},
                1
            ),
            new Question(
                "Next in sequence: 3, 6, 12, 24, __?",
                new string[] {"36","48","40","30"},
                1
            ),
            new Question(
                "What is 144 divided by 12?",
                new string[] {"10","11","12","13"},
                2
            ),
            new Question(
                "Next letter: A, D, G, J, __?",
                new string[] {"L","M","N","K"},
                1
            ),
            new Question(
                "What is 15 percent of 200?",
                new string[] {"20","25","30","35"},
                2
            ),
            new Question(
                "How many sides does a pentagon have?",
                new string[] {"4","5","6","7"},
                1
            ),
            new Question(
                "If 2x = 14, what is x?",
                new string[] {"5","6","7","8"},
                2
            ),
            new Question( // Fixed arithmetic check for 8x8 which was missing from the older version
                "What is 20 percent of 150?",
                new string[] {"25","30","35","40"},
                1
            ),
            new Question(
                "What is 8 x 8?",
                new string[] {"56","60","64","72"},
                2
            ),
            new Question(
                "What is 100 divided by 4?",
                new string[] {"20","25","30","35"},
                1
            )
        };
    }

    public void ShowQuestion()
    {
        int index = Random.Range(0, questions.Count);
        currentQuestion = questions[index];  // ← set FIRST
        questionStartTime = Time.time;
        questionActive = true;               // ← set SECOND
        Debug.Log("Question: " + currentQuestion.text);
    }

    public void SubmitAnswer(int index)
    {
        if (!questionActive) return;
        if (currentQuestion == null) return;

        float reactionTime = Time.time - questionStartTime;
        
        if (index == currentQuestion.correctIndex)
        {
            GameManager.Instance.CorrectAnswer();
            Debug.Log("Correct! Reaction time: " + reactionTime);
            feedbackText = "CORRECT! +20";
            feedbackColor = Color.green;
        }
        else
        {
            bool isImpulsive = reactionTime < 0.8f;
            GameManager.Instance.WrongAnswer(isImpulsive);
            Debug.Log("Wrong! Impulsive: " + isImpulsive);
            feedbackText = "WRONG! -10";
            feedbackColor = Color.red;
        }
        feedbackTimer = 1.5f;

        // Do NOT set currentQuestion = null here
        // Just set questionActive = false
        // OnGUI checks questionActive first so it stops
        // drawing immediately
        questionActive = false;
    }

    public bool IsQuestionActive() {
        return questionActive;
    }

    void OnGUI()
    {
        if (feedbackTimer > 0f && feedbackText != "")
        {
            GUIStyle feedStyle = new GUIStyle(GUI.skin.label);
            feedStyle.fontSize = 32;
            feedStyle.fontStyle = FontStyle.Bold;
            feedStyle.normal.textColor = feedbackColor;
            feedStyle.alignment = TextAnchor.MiddleCenter;

            GUI.Label(new Rect(
                Screen.width/2 - 150,
                Screen.height/2 - 100,
                300, 60),
                feedbackText, feedStyle);
        }

        if (!questionActive) return;
        if (currentQuestion == null) return;

        float w = 600, h = 400;
        float x = (Screen.width - w) / 2;
        float y = (Screen.height - h) / 2;

        GUI.color = new Color(0, 0, 0, 0.85f);
        GUI.DrawTexture(new Rect(x, y, w, h),
            Texture2D.whiteTexture);
        GUI.color = Color.white;

        GUIStyle titleStyle = new GUIStyle(GUI.skin.label);
        titleStyle.fontSize = 22;
        titleStyle.normal.textColor = Color.white;
        titleStyle.wordWrap = true;
        titleStyle.alignment = TextAnchor.MiddleCenter;

        GUIStyle btnStyle = new GUIStyle(GUI.skin.button);
        btnStyle.fontSize = 18;
        btnStyle.fixedHeight = 50;

        GUI.Label(new Rect(x + 20, y + 20, w - 40, 80),
            currentQuestion.text, titleStyle);

        for (int i = 0; i < currentQuestion.options.Length; i++)
        {
            if (GUI.Button(
                new Rect(x + 40, y + 120 + (i * 60), w - 80, 50),
                currentQuestion.options[i], btnStyle))
            {
                SubmitAnswer(i);
            }
        }
    }
}
