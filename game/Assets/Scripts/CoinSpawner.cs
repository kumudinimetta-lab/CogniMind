using UnityEngine;
using System.Collections;

public class CoinSpawner : MonoBehaviour
{
    public GameObject coinPrefab;
    public GameObject bombPrefab;

    void Start()
    {
        StartCoroutine(SpawnCoins());
        StartCoroutine(SpawnBombs());
    }

    IEnumerator SpawnCoins()
    {
        while (true)
        {
            yield return new WaitForSeconds(2f);
            if (GameManager.Instance != null && 
                GameManager.Instance.gameActive)
            {
                int[] lanes = new int[] { 0, 1, 2 };
                float spawnY = lanes[Random.Range(0, lanes.Length)];
                Vector3 pos = new Vector3(12f, spawnY, 0f);
                if (coinPrefab != null)
                    Instantiate(coinPrefab, pos, 
                        Quaternion.identity);
            }
        }
    }

    IEnumerator SpawnBombs()
    {
        while (true)
        {
            yield return new WaitForSeconds(4f);
            if (GameManager.Instance != null && 
                GameManager.Instance.gameActive)
            {
                int[] lanes = new int[] { 0, 1, 2 };
                float spawnY = lanes[Random.Range(0, lanes.Length)];
                Vector3 pos = new Vector3(12f, spawnY, 0f);
                if (bombPrefab != null)
                    Instantiate(bombPrefab, pos, 
                        Quaternion.identity);
            }
        }
    }
}
