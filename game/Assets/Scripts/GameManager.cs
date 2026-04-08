using UnityEngine;

public class GameManager : MonoBehaviour
{
    public static GameManager Instance { get; private set; }

    public int score = 0;
    public int coinsCollected = 0;
    public int bombHits = 0;
    public int correctAnswers = 0;
    public int wrongAnswers = 0;
    public int impulseEvents = 0;
    public float sessionDuration = 0f;
    public float gameDuration = 60f;
    public float timeRemaining = 60f;
    public bool gameActive = false;

    void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }
        Instance = this;
        DontDestroyOnLoad(gameObject);
    }

    void Start()
    {
        timeRemaining = gameDuration;
        gameActive = true;
        sessionDuration = 0f;
        Debug.Log("GameManager Start() called. Timer begins now.");
    }

    void Update()
    {
        if (!gameActive) return;

        float dt = Time.deltaTime;
        timeRemaining -= dt;
        sessionDuration += dt;

        if (timeRemaining <= 0f)
        {
            timeRemaining = 0f;
            gameActive = false;
            Debug.Log("60 seconds reached. Calling EndGame.");
            EndGame();
        }
    }

    public void EndGame()
    {
        gameActive = false;
        Debug.Log("EndGame called. Score: " + score);
        if (DataExporter.Instance != null)
            DataExporter.Instance.ExportSession();
    }

    public void AddScore(int points)
    {
        score += points;
    }

    public void CoinCollected()
    {
        coinsCollected++;
        score += 10;
        if (coinsCollected % 5 == 0)
        {
            if (QuestionManager.Instance != null &&
                !QuestionManager.Instance.IsQuestionActive())
            {
                QuestionManager.Instance.ShowQuestion();
            }
        }
    }

    public void BombHit()
    {
        bombHits++;
        impulseEvents++;
        score = Mathf.Max(0, score - 15);
    }

    public void CorrectAnswer()
    {
        correctAnswers++;
        score += 20;
    }

    public void WrongAnswer(bool wasImpulsive)
    {
        wrongAnswers++;
        if (wasImpulsive) impulseEvents++;
        score = Mathf.Max(0, score - 10);
    }
}
