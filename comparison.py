from rouge import Rouge

def compare_summaries_to_baseline(baseline_summary: str, rag_summary: str, openai_summary: str) -> str:
    """
    Compare the baseline summary with RAG and OpenAI generated summaries using ROUGE scores.

    Args:
        baseline_summary (str): The baseline summary.
        rag_summary (str): The RAG generated summary.
        openai_summary (str): The OpenAI generated summary.

    Returns:
        str: Formatted comparison result of ROUGE scores.
    """
    # Ensure all summaries are provided
    if not baseline_summary or not rag_summary or not openai_summary:
        return "Error: Missing one or more summaries for comparison."
    
    # Initialize ROUGE scorer
    rouge = Rouge()
    
    # Calculate ROUGE scores for baseline vs RAG summary and baseline vs OpenAI summary
    scores_baseline_vs_rag_summary = rouge.get_scores(baseline_summary, rag_summary)
    scores_baseline_vs_openai_summary = rouge.get_scores(baseline_summary, openai_summary)
    
    # Format ROUGE scores into a readable string
    def format_scores(scores):
        """
        Format the ROUGE scores into a readable string.

        Args:
            scores (list[dict]): The ROUGE scores.

        Returns:
            str: Formatted string of ROUGE scores.
        """
        result = ""
        for metric, values in scores[0].items():
            result += f"{metric}:\n"
            result += f"  Precision: {values['p']:.4f}\n"
            result += f"  Recall: {values['r']:.4f}\n"
            result += f"  F1 Score: {values['f']:.4f}\n"
        return result
    
    # Calculate percentage increase between two values
    def calculate_percentage_increase(old_value, new_value):
        """
        Calculate the percentage increase from old_value to new_value.

        Args:
            old_value (float): The original value.
            new_value (float): The new value.

        Returns:
            float: The percentage increase.
        """
        if old_value == 0:
            return "undefined" if new_value == 0 else "infinite"
        return ((new_value - old_value) / abs(old_value)) * 100
    
    # Format the percentage increases between OpenAI and RAG summaries
    def format_percentage_increases(scores_openai, scores_rag):
        """
        Format the percentage increases between OpenAI and RAG summaries.

        Args:
            scores_openai (list[dict]): The ROUGE scores for OpenAI summary.
            scores_rag (list[dict]): The ROUGE scores for RAG summary.

        Returns:
            str: Formatted string of percentage increases.
        """
        result = ""
        for metric in scores_openai[0].keys():
            result += f"{metric} Percentage Increases:\n"
            result += f"  Precision: {calculate_percentage_increase(scores_openai[0][metric]['p'], scores_rag[0][metric]['p']):.2f}%\n"
            result += f"  Recall: {calculate_percentage_increase(scores_openai[0][metric]['r'], scores_rag[0][metric]['r']):.2f}%\n"
            result += f"  F1 Score: {calculate_percentage_increase(scores_openai[0][metric]['f'], scores_rag[0][metric]['f']):.2f}%\n"
        return result
    
    # Prepare the comparison result
    comparison_result = "Comparing RAG Enhanced Summary to Baseline:\n"
    comparison_result += format_scores(scores_baseline_vs_rag_summary)
    comparison_result += "\nComparing OpenAI Summary to Baseline:\n"
    comparison_result += format_scores(scores_baseline_vs_openai_summary)
    
    comparison_result += "\nPercentage Increase from OpenAI Summary to RAG Enhanced Summary:\n"
    comparison_result += format_percentage_increases(scores_baseline_vs_openai_summary, scores_baseline_vs_rag_summary)
    
    return comparison_result