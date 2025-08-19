# SageMaker Llama3 8B Parameters Guide

## Common Parameters

### Core Generation Parameters

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `inputs` | string | required | - | The input text prompt for generation |
| `max_new_tokens` | integer | 100 | 1-2048 | Maximum number of new tokens to generate |
| `temperature` | float | 0.7 | 0.0-2.0 | Controls randomness (0.0 = deterministic, higher = more random) |
| `top_p` | float | 0.9 | 0.0-1.0 | Nucleus sampling threshold |
| `top_k` | integer | 50 | 1-100 | Top-k sampling (consider only top k tokens) |
| `do_sample` | boolean | true | true/false | Whether to use sampling or greedy decoding |

### Advanced Parameters

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `repetition_penalty` | float | 1.0 | 0.1-2.0 | Penalty for repeating tokens |
| `length_penalty` | float | 1.0 | 0.1-2.0 | Penalty for sequence length |
| `num_return_sequences` | integer | 1 | 1-10 | Number of sequences to return |
| `pad_token_id` | integer | - | - | Token ID for padding |
| `eos_token_id` | integer | - | - | Token ID for end of sequence |

## Parameter Usage Examples

### Conservative Generation (More Predictable)
```json
{
    "inputs": "Explain quantum computing:",
    "parameters": {
        "max_new_tokens": 150,
        "temperature": 0.3,
        "top_p": 0.8,
        "do_sample": true,
        "repetition_penalty": 1.1
    }
}
```

### Creative Generation (More Diverse)
```json
{
    "inputs": "Write a creative story about:",
    "parameters": {
        "max_new_tokens": 300,
        "temperature": 0.9,
        "top_p": 0.95,
        "top_k": 40,
        "do_sample": true,
        "repetition_penalty": 1.2
    }
}
```

### Deterministic Generation (Reproducible)
```json
{
    "inputs": "List the steps to:",
    "parameters": {
        "max_new_tokens": 200,
        "temperature": 0.0,
        "do_sample": false
    }
}
```

## Parameter Tuning Tips

### Temperature
- **0.0-0.3**: Very focused, deterministic responses
- **0.4-0.7**: Balanced creativity and coherence
- **0.8-1.0**: More creative and diverse
- **1.0+**: Very creative but potentially less coherent

### Top-p (Nucleus Sampling)
- **0.1-0.5**: Very focused vocabulary
- **0.6-0.8**: Balanced vocabulary selection
- **0.9-0.95**: Diverse vocabulary
- **0.95+**: Maximum vocabulary diversity

### Max New Tokens
- **10-50**: Short responses, summaries
- **50-150**: Medium responses, explanations
- **150-500**: Long responses, detailed content
- **500+**: Very long content (be mindful of costs)

## Common Use Cases

### Question Answering
```json
{
    "inputs": "Q: What is machine learning? A:",
    "parameters": {
        "max_new_tokens": 100,
        "temperature": 0.3,
        "top_p": 0.8
    }
}
```

### Code Generation
```json
{
    "inputs": "Write a Python function that:",
    "parameters": {
        "max_new_tokens": 200,
        "temperature": 0.2,
        "top_p": 0.9,
        "repetition_penalty": 1.1
    }
}
```

### Creative Writing
```json
{
    "inputs": "Once upon a time,",
    "parameters": {
        "max_new_tokens": 400,
        "temperature": 0.8,
        "top_p": 0.95,
        "repetition_penalty": 1.2
    }
}
```

### Summarization
```json
{
    "inputs": "Summarize the following text: [TEXT]",
    "parameters": {
        "max_new_tokens": 100,
        "temperature": 0.3,
        "top_p": 0.8
    }
}
```

## Troubleshooting Common Issues

### Issue: Repetitive Output
**Solution**: Increase `repetition_penalty` (try 1.1-1.3)

### Issue: Incoherent Output
**Solution**: Lower `temperature` (try 0.3-0.7) and `top_p` (try 0.8-0.9)

### Issue: Too Conservative/Boring
**Solution**: Increase `temperature` (try 0.7-0.9) and `top_p` (try 0.9-0.95)

### Issue: Output Too Short
**Solution**: Increase `max_new_tokens` and check if the model is hitting EOS token early

### Issue: Output Too Long
**Solution**: Decrease `max_new_tokens` or add explicit stopping instructions in prompt

## Cost Optimization

- Use lower `max_new_tokens` for shorter responses
- Use `temperature=0.0` and `do_sample=false` for deterministic, cacheable responses
- Consider batch processing multiple prompts if supported
- Monitor token usage to optimize costs

## Performance Tips

- Shorter prompts generally process faster
- Lower `max_new_tokens` reduces latency
- Deterministic generation (`temperature=0.0`) may be slightly faster
- Consider prompt engineering to get desired output with fewer tokens
