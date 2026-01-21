import json
import time
import os
import openai
from icecream import ic
from datetime import datetime
import subprocess



def get_time_date_string():
    now = datetime.now()
    return f"_time{now.hour:02}{now.minute:02}_date{now.day:02}_{now.month:02}_{now.year}"

time_now = get_time_date_string()

USER_MD_FILE_PATH = f"md_files/user{time_now}.md"
USER_JSON_FILE_PATH = f"json_files/user{time_now}.json"
USER_FILE_TEMP_PATH = "user.tmp"
API_KEY_PATH = < absolute file path of .txt file that contains openai api key>
input_end_str = "end"
write_done_str = "done"

time_key = "TIME"                 
extra_info_key= "INFO"                 
line_lenght_key = "LINE_LENGTH"
n_iterations_key = "N_ITERATIONS"
sys_state_key = "SYS_STATE"
question_key = "question"
start_json_dict = {
    extra_info_key: ["write 'end' at the end to make process start working with thi info given.",
                     "refer to an text saved and add extra text for it then to be given to llm" ,
                     "by writing ' <extra text here> target( < first key to refer to> <second key> ... <last key you want to refer to and use as aargument to llm> ) end' "],
    time_key: 3,
    line_lenght_key: 50,
    n_iterations_key:2,
    question_key: " here you write text that you give to llm, write end at the end when you are done, "}





def get_api_key():

    with open(API_KEY_PATH, "r") as f:
        api_key= f.read()
        print("api_key",api_key)
        return api_key

    raise ValueError

def read_json():
    with open(USER_JSON_FILE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def write_json(data):
    # Write to temp file
    with open(USER_FILE_TEMP_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    # Atomic replace
    os.replace(USER_FILE_TEMP_PATH, USER_JSON_FILE_PATH)

def uppdate_markdown(markdown_data):
    for pair in markdown_data:
        if (not isinstance(pair,list)) or (len(pair)!=2):
            ic(markdown_data)
            raise ValueError
    line= "="*30
    big_line = f"## {line}"
    with open(USER_MD_FILE_PATH, "w", encoding="utf-8") as f:
        for i, pair in enumerate(markdown_data):
            f.write("\n\n\n\n\n\n\n"+big_line+"\n\n")
            f.write(f"## {i+1}")
            f.write("\n\n---**question**--------------------------------\n\n")
            f.write(pair[0].strip())
            f.write("\n\n---**answer**----------------------------------\n\n")
            f.write(pair[1].strip())
            f.write("\n\n")

        
        return 
    raise ValueError

def call_llm(info: str) -> str:
    API_KEY = get_api_key()
    client = openai.OpenAI(api_key=API_KEY)
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",  # check available models
        messages=[
            {"role": "system", "content": "you should help me understand"},
            {"role": "user", "content": info + " only talk about the subject"}
        ]
    )
    return response.choices[0].message.content

def split_into_parts(text, n_parts):

    copy_text = text
    tot_length = len(text)
    part_floor_length = tot_length//n_parts

    parts = [] 
    while len(copy_text)>=part_floor_length:
        part = copy_text[0:part_floor_length]
        copy_text = copy_text[part_floor_length:]
        parts.append(part)

    parts[-1]+=copy_text

    if len(parts)!=n_parts:
        print(n_parts)
        print(len(parts))
        ic(parts)
        raise ValueError

    return parts

def make_text_as_list_of_padded_strings(text, line_length):
    text = text.replace("\n", " ")
    words = text.split()

    out_list = []
    line = ""

    for word in words:
        # Case: word longer than line_length
        if len(word) > line_length:
            if line:
                out_list.append(line.ljust(line_length))
                line = ""
            out_list.append(word)
            continue

        # Check if word fits in current line
        if len(line) + (1 if line else 0) + len(word) <= line_length:
            if line:
                line += " "
            line += word
        else:
            out_list.append(line.ljust(line_length))
            line = word

    if line:
        out_list.append(line.ljust(line_length))

    return out_list

def get_answer_text_as_string(x):
    answer=x[1]   #here we get value that is here called "x" from dictionary key. The value is a list [ question to llm, answer from llm as a list of strings
    if isinstance(answer, list):
        return " ".join(answer)
    return str(answer)             #what is returned is this answer but as a string

def create_md():

    os.makedirs(os.path.dirname(USER_MD_FILE_PATH), exist_ok=True)# we create directory for md files if it does not exist
    
    if not os.path.exists(USER_MD_FILE_PATH):
        with open(USER_MD_FILE_PATH,"w",encoding="utf-8") as f:
            f.write("no value yet")

def create_json():
    os.makedirs(os.path.dirname(USER_JSON_FILE_PATH), exist_ok=True)  # we create directory for json files if it does not exist
    if not os.path.exists(USER_JSON_FILE_PATH):                       #then we create jsonfile for this script while it runs and add teh default dictionary 
        try:
            with open(USER_JSON_FILE_PATH,"w",encoding="utf-8") as f:
                json.dump(start_json_dict,f,indent=2)                   
        except Exception as e:
            ic(e)
            raise ValueError
        
    write_json(start_json_dict)

def main():

    answer_key = "aaa"   
    answer_alphabet_idx=0
    alphabet="ABCDEFGHIJKLMNOPGRS"

    #create directorys and files and fill the file with default values
    create_md()
    create_json()

    #initial
    markdown_data = []
    read_time=5
    i=0
    while True:

        
        time.sleep(read_time)

        data = read_json()
        read_time = data.get(time_key, "")
        line_length = int(data.get(line_lenght_key,""))
        n_parts = int(data.get(n_iterations_key,""))

        #get question from content
        question0 = data.get(question_key, "")
        data[question_key]= " 1done"
        #
        if (question0.strip()).endswith(input_end_str) and ("target(" in question0) and not((question0.strip()).endswith(write_done_str)):
            ic("we go in target block")
            extra0,s0 = question0.split("target(")
            s1,extra1 = s0.split(")")
            inside_target_s =s1
            extra_text = extra1+extra0
            target_keys = inside_target_s.split()

            timestamp = get_time_date_string()
            for key in target_keys:

                if key not in data:
                    ic("key was not in data")
                    input("continue")
                    continue
                
                base_question = get_answer_text_as_string(data[key]) + extra_text
                base_answer = call_llm(base_question)
                base_key = key+"__"+timestamp+"_"

                markdown_data.append([f"key-name:{base_key}\n"+base_question, base_answer])
                uppdate_markdown(markdown_data)

                data[base_key] = [base_answer,make_text_as_list_of_padded_strings(base_answer,line_length)]
                write_json(data)

                parts = split_into_parts(base_answer, n_parts)

                for part_idx,part in enumerate(parts):
                    key_inner = f"{base_key}_{part_idx}"
                    inner_inp_text = part + " explain this with much more detail, give examples and be specific\n" + extra_text+"\n"
                    expanded_answer = call_llm(inner_inp_text)
                    
                    markdown_data.append([f"key-name:{key_inner}"+part, expanded_answer]) # markdown: part / expanded answer
                    uppdate_markdown(markdown_data)
                    
                    data[key_inner] = [inner_inp_text,make_text_as_list_of_padded_strings(expanded_answer,line_length)] # write expanded answer
                    write_json(data)


            data[question_key]= "  2done"
            write_json(data)
            



        if (question0.strip()).endswith(input_end_str) and not("target(" in question0) and not((question0.strip()).endswith(write_done_str)):
            ic("we are in the normal request block")
            #--- first write
            i+=1
            
            read_time = data.get("TIME", "")
            line_length = int(data.get("LINE_LENGTH",""))
            data[question_key] = question0 + write_done_str    #update content with first answer
            answer0 = call_llm(question0)
            
            markdown_data.append([f"key-name:{question_key}\n"+question0,answer0])
            uppdate_markdown(markdown_data)
            
            data[answer_key] = [question0,make_text_as_list_of_padded_strings(answer0,line_length)]
            
            #write to json
            write_json(data)
            #------


            #== we do the parts ==
            inner_key_base = answer_key #we make copy of answerkey to mutable lowerlvl key
            enulis_divided_answer = list(enumerate(split_into_parts(answer0,n_parts)))

            
            for index,part_of_answer in enulis_divided_answer:
                inner_key= f"{inner_key_base}_{index}"

                bigger_context= ""
                if True:#we get bigger context
                    indexes_used="  "
                    for indexInner,partInner in enulis_divided_answer:
                        if index == indexInner-1 and (str(index) not in indexes_used):
                            bigger_context+=partInner
                            indexes_used+= f" {index} "
                        if index == indexInner and (str(index) not in indexes_used):
                            bigger_context+=partInner
                            indexes_used+= f" {index} "
                        if index == indexInner+1 and (str(index) not in indexes_used):
                            bigger_context+=partInner
                            indexes_used+= f" {index} "

                    bigger_context= bigger_context[-3000:]
                text = bigger_context + "\nexplain this following text with much more detail ad and give more examples:(\n"+part_of_answer+"\n)"
                answer_i = call_llm(text)  #we get inner more detailed explaination
                
                markdown_data.append([f"key-name:{inner_key}\n"+part_of_answer,answer_i])
                uppdate_markdown(markdown_data)
                
                #here we write it to the json
                data[inner_key] = [text,make_text_as_list_of_padded_strings(answer_i,line_length)]
                write_json(data)
                

            answer_alphabet_idx = answer_alphabet_idx+1 %(len(alphabet)-3)
            answer_key+=alphabet[answer_alphabet_idx]
            #====






        

if __name__=="__main__":
    main()